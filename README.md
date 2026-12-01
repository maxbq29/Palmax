# Palmax ERP

Backoffice web para una empresa de aceite de palma (cultivo, transporte de fruta y extracción).
Esta primera fase cubre **Compras** de punta a punta, junto con **Seguridad**, **Presupuesto**,
**Inventarios (PEPS)** y todos los **catálogos**.

| Capa | Tecnología |
|---|---|
| Base de datos | SQL Server 2025 |
| Backend / API | Python 3.13 · FastAPI · SQLAlchemy 2 · pymssql · JWT |
| Frontend | React 18 (JavaScript) · Vite · Tailwind CSS 4 · React Router · lucide-react |

---

## Arranque rápido con Docker

```bash
docker compose up --build
```

* Frontend: http://localhost:8080
* API y documentación Swagger: http://localhost:8000/docs
* SQL Server: `localhost,14333` (usuario `sa`, contraseña `Palmax#2026Dev` o la variable `SA_PASSWORD`)

Al iniciar, el contenedor `api` crea la base de datos `Palmax`, las tablas, los datos iniciales y
**documentos de compras de demostración** (solo si la base está vacía). Para empezar desde cero y
volver a cargarlos:

```bash
docker compose down -v
```

```bash
docker compose up --build
```

### Datos de demostración

`python -m app.seed --demo` genera, a través de la API real, documentos de noviembre 2026 en todos
los estatus: 17 requisiciones (pendientes, autorizadas, parciales, completas, rechazadas y
canceladas) con sus cotizaciones en PDF, 12 órdenes de compra (incluidas una en USD, una rechazada,
una cancelada y varias esperando autorización) y entradas de almacén y de servicio, una de ellas
cancelada. Con eso también quedan llenos existencias, kardex, el disponible presupuestal y las
bandejas de autorización de `lhernandez`, `amartinez`, `mlopez` y `rgarcia`.

### Usuarios de demostración

Todos usan la contraseña **`Palmax2026!`**.

| Usuario | Perfil | Uso en el flujo |
|---|---|---|
| `admin` | Administrador | Acceso total |
| `jperez` | Solicitante | Captura requisiciones (CC-CUL01, CC-CUL02, CC-TRA) |
| `mlopez` | Responsable de centro de costos | Responsable de CC-CUL01 y CC-CUL02 |
| `rgarcia` | Responsable de centro de costos | Responsable de CC-TRA, CC-EXT y CC-MAN |
| `cramirez` | Comprador | Genera órdenes de compra |
| `lhernandez` | Jefe de compras | Valida todas las OC |
| `amartinez` | Dirección general | Autoriza OC mayores a $100,000 |
| `ftorres` | Almacenista | Registra entradas de almacén y de servicio |

## Ejecución local (sin Docker para la app)

Requisitos: Python 3.11 o superior, Node 20 o superior y un SQL Server accesible.

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env            # ajuste DATABASE_URL
python -m app.seed --crear-bd --demo   # crea la BD, las tablas, los datos iniciales y la demostración
uvicorn app.main:app --reload --port 8000
```

```bash
cd frontend
npm install
npm run dev                     # http://localhost:5173 (con proxy de /api a :8000)
```

Otros comandos del backend:

```bash
python -m app.seed --reset --demo   # BORRA y recrea todas las tablas con datos iniciales y demostración (solo desarrollo)
```

```bash
python -m app.seed --ddl > ../database/01_esquema.sql   # regenera el script DDL de SQL Server
```

```bash
python -m pytest             # pruebas de integración (usan la BD PalmaxTest; ver tests/conftest.py)
```

---

## Convención de nombres de la base de datos

* **Tablas**: `<MÓDULO>[Mast|Det]<Nombre>`. `Mast` es el encabezado y `Det` el detalle; un catálogo simple no lleva ninguno.
  * `COMMastOrdenCompra`, `COMDetOrdenCompra`, `GENMoneda`, `PTOCentroCosto`
* **Módulos**: `SEG` (seguridad), `GEN` (catálogos generales), `PTO` (presupuesto), `COM` (compras) e `INV` (inventarios).
* **Columnas con prefijo de tipo**: `int`, `big` (BIGINT), `vch` (VARCHAR), `dec` (DECIMAL), `dte` (DATE), `dtm` (DATETIME2), `bit` y `vbn` (VARBINARY).
* **Llave primaria**: `int<Tabla>Key`, por ejemplo `intCOMMastOrdenCompraKey`.
* **Llave foránea**: `int<TablaDestino>Link`, por ejemplo `intCOMMastOrdenCompraLink`. Cuando una tabla referencia otra con un rol, se agrega el rol: `intSEGUsuarioResponsableLink`.
* **Restricciones**: `PK_<Tabla>`, `FK_<Tabla>_<Columna>`, `UQ_...` e `IX_...`.
* **Auditoría en todas las tablas**: `bitActivo` (baja lógica), `intSEGUsuarioCreaLink`, `dtmFechaCrea`, `intSEGUsuarioModificaLink` y `dtmFechaModifica`. Se llenan automáticamente con el usuario de la sesión.

Los modelos SQLAlchemy (`backend/app/models/`) son la fuente de verdad. El script equivalente para DBA
está en [`database/01_esquema.sql`](database/01_esquema.sql) (53 tablas).

## Seguridad

* **Usuarios** (`SEGUsuario`), **perfiles** (`SEGPerfil`) y su relación (`SEGUsuarioPerfil`, un perfil por usuario).
* **Ventanas** (`SEGVentana`) agrupadas en **módulos** (`SEGModulo`); generan el menú.
* **Permisos** (`SEGPermiso`):
  * estándar: Consultar, Alta, Modificar, Baja y Exportar;
  * especiales: Autorizar, Rechazar y Cancelar.
* **Permisos por ventana** (`SEGVentanaPermiso`): define qué permisos aplican a cada ventana.
* **Permisos por perfil** (`SEGPerfilPermiso`): matriz perfil × ventana × permiso. La API valida cada operación con estos permisos.
* A cada usuario se le asignan **centros de costos** y **cuentas contables**; solo puede requisitar con los suyos.
* El perfil `ADMIN` tiene acceso total.
* Si un usuario tiene la marca `bitCambiarContrasena`, se le obliga a cambiar la contraseña al entrar.

## Flujo de compras

```
Requisición ──► Autorización (responsable del CC, con 3 cotizaciones) ──► Orden de compra
      ──► Autorizaciones por monto ──► Entradas (almacén / servicio, parciales) ──► Inventario PEPS
```

1. **Requisición** (`COMMastRequisicion`, `COMDetRequisicion`, `COMDetRequisicionCotizacion`)
   * Es de materiales o de servicios, lleva un centro de costos y una cuenta contable por partida.
   * Requiere **3 cotizaciones** (parámetro `COM_COTIZACIONES_MINIMAS`), cada una con su archivo adjunto, y se marca la seleccionada.
   * La autoriza o rechaza el **responsable del centro de costos**.
   * Estatus: Pendiente, Autorizada, Parcial (parte ya ordenada), Completa, Cancelada y Rechazada.
2. **Orden de compra** (`COMMastOrdenCompra`, `COMDetOrdenCompra`)
   * Se genera desde partidas de requisiciones autorizadas. Una OC puede juntar varias requisiciones y una requisición puede repartirse en varias OC, con cantidades parciales por partida.
   * Se indica la cotización seleccionada. Los impuestos (IVA, retención de IVA y retención de ISR) se capturan por partida.
   * Puede ser en MXN o USD; el tipo de cambio se toma del catálogo a la fecha de la OC.
3. **Autorización de OC** (`COMNivelAutorizacion`, `COMNivelAutorizacionUsuario`, `COMDetOrdenCompraAutorizacion`)
   * Los niveles se evalúan contra el **total de la OC en MXN** y son configurables en el catálogo:

   | Orden | Nivel | Rango (MXN) | Quién autoriza |
   |---|---|---|---|
   | 1 | Validación del jefe de compras | todas | usuarios del nivel (`lhernandez`) |
   | 2 | Responsable del centro de costos | 10,000.01 – 100,000.00 | responsable de cada CC de la OC |
   | 3 | Dirección general | más de 100,000.00 | usuarios del nivel (`amartinez`) |

   * Los niveles se autorizan en orden. Si alguno rechaza, la OC queda **Rechazada** y las cantidades regresan a la requisición.
   * Estatus de la OC: **Pendiente** (falta autorización), **Autorizada**, **Parcial** (recepción parcial), **Completa**, **Cancelada** y **Rechazada**.
   * Para que arriba de $100,000 firme también el responsable del CC, deje vacío el *monto máximo* del nivel 2.
4. **Entradas** (`COMMastEntrada`, `COMDetEntrada`)
   * **Almacén** (materiales): por cantidad y a un almacén. Cada entrada crea una **capa PEPS** (`INVCapaInventario`), un movimiento de kardex (`INVMovimiento`) y actualiza `INVExistencia`. El costo se lleva en MXN.
   * **Servicio**: por **porcentaje de avance**, con un acumulado máximo de 100%.
   * Se permiten entradas parciales. Una entrada se puede cancelar mientras su material no haya tenido salidas.
   * La función `consumir_peps` (`backend/app/services/inventario.py`) ya está lista para el módulo de salidas.

## Presupuesto

* Cuentas contables jerárquicas (`PTOCuentaContable`; solo las *afectables* se usan en documentos) y centros de costos con responsable.
* Presupuesto anual por centro de costos y cuenta con detalle mensual (`PTOMastPresupuesto`, `PTODetPresupuesto`).
* El **disponible** se calcula en MXN sin impuestos:

  ```
  disponible = presupuesto − requisitado − comprometido − ejercido
  ```

  * requisitado: requisiciones vigentes aún sin OC;
  * comprometido: OC vigentes aún sin recibir;
  * ejercido: entradas registradas.
* Al guardar una requisición u OC se valida contra el disponible:
  * `PTO_BLOQUEAR_EXCEDENTE`: `0` = solo advierte, `1` = bloquea;
  * `PTO_PERIODO_VALIDACION`: `ANUAL` o `MENSUAL`.

## Catálogos

Todos los campos seleccionables provienen de un catálogo con su ventana CRUD. Las altas, bajas
lógicas, modificaciones, la reactivación y la exportación a CSV respetan los permisos.

Los catálogos simples usan un **CRUD genérico** (`backend/app/catalogos.py`) que deduce los campos del
modelo según el prefijo de cada columna. Para agregar un catálogo nuevo basta con crear el modelo,
registrarlo y dar de alta su ventana.

* **GEN**: monedas, tipos de cambio (con importación del FIX de Banxico), países, estados, tipos de proveedor, unidades de medida (con clave SAT), condiciones y formas de pago, bancos, departamentos, tipos de ubicación, ubicaciones (plantaciones, extractora, vivero, oficinas), estatus, folios y parámetros.
* **COM**: proveedores (con contactos y cuentas bancarias), servicios, tipos de compra, prioridades, niveles de autorización y autorizadores.
* **INV**: materiales, familias, almacenes y tipos de movimiento.
* **PTO**: cuentas contables, centros de costos y su asignación a usuarios.

### Tipo de cambio

Los datos iniciales incluyen los días hábiles de **noviembre 2026** marcados como `ESTIMADO`.
**No son los valores oficiales.** Para cargar el FIX oficial:

1. configure `BANXICO_TOKEN` (token gratuito del SIE de Banxico);
2. use el botón **Importar de Banxico** en *Catálogos generales → Tipos de cambio*, que reemplaza los valores para el rango elegido.

## Estructura del proyecto

```
backend/
  app/
    models/        modelos por módulo (seg, gen, pto, inv, com)
    routers/       endpoints REST
    services/      reglas de negocio (compras, presupuesto, inventario PEPS, folios, tipo de cambio)
    catalogos.py   registro del CRUD genérico
    seed/          datos iniciales y comando de inicialización
  tests/           pruebas de integración contra SQL Server
frontend/
  src/
    components/    layout, tabla, controles
    pages/         pantallas por módulo
database/
  01_esquema.sql   script DDL generado
docker-compose.yml
```

## Pendiente para las siguientes fases

* Salidas de almacén (consumo PEPS), traspasos y ajustes de inventario.
* Módulos de cultivo, transporte de fruta y proceso de extracción.
* Notificaciones por correo a los autorizadores.
* Cierre manual de OC parciales que ya no se surtirán.

"""Datos iniciales de Palmax (catálogos, seguridad, presupuesto y datos de demostración)."""

MODULOS = [  # clave, nombre, icono, orden
    ("COM", "Compras", "shopping-cart", 1),
    ("INV", "Inventarios", "boxes", 2),
    ("PTO", "Presupuesto", "wallet", 3),
    ("GEN", "Catálogos generales", "book", 4),
    ("SEG", "Seguridad", "shield", 5),
]

PERMISOS = [  # clave, nombre, especial, orden
    ("CONSULTAR", "Consultar", False, 1),
    ("ALTA", "Alta", False, 2),
    ("MODIFICAR", "Modificar", False, 3),
    ("BAJA", "Baja", False, 4),
    ("EXPORTAR", "Exportar", False, 5),
    ("AUTORIZAR", "Autorizar", True, 6),
    ("RECHAZAR", "Rechazar", True, 7),
    ("CANCELAR", "Cancelar", True, 8),
]

CRUD = ["CONSULTAR", "ALTA", "MODIFICAR", "BAJA", "EXPORTAR"]
FLUJO = ["CONSULTAR", "ALTA", "MODIFICAR", "EXPORTAR", "AUTORIZAR", "RECHAZAR", "CANCELAR"]
ENTRADA = ["CONSULTAR", "ALTA", "EXPORTAR", "CANCELAR"]
CONSULTA = ["CONSULTAR", "EXPORTAR"]
MATRIZ = ["CONSULTAR", "MODIFICAR"]


def cat(clave):
    return f"/catalogos/{clave}"


VENTANAS = [  # modulo, clave, nombre, ruta, orden, permisos
    ("COM", "COM_REQUISICION", "Requisiciones", "/compras/requisiciones", 1, FLUJO),
    ("COM", "COM_ORDEN_COMPRA", "Órdenes de compra", "/compras/ordenes", 2, FLUJO),
    ("COM", "COM_ENTRADA_ALMACEN", "Entradas de almacén", "/compras/entradas/MAT", 3, ENTRADA),
    ("COM", "COM_ENTRADA_SERVICIO", "Entradas de servicio", "/compras/entradas/SER", 4, ENTRADA),
    ("COM", "COM_PROVEEDOR", "Proveedores", "/compras/proveedores", 5, CRUD),
    ("COM", "COM_SERVICIO", "Servicios", cat("COM_SERVICIO"), 6, CRUD),
    ("COM", "COM_NIVEL_AUTORIZACION", "Niveles de autorización OC", cat("COM_NIVEL_AUTORIZACION"), 7, CRUD),
    ("COM", "COM_NIVEL_AUTORIZACION_USUARIO", "Autorizadores de OC", cat("COM_NIVEL_AUTORIZACION_USUARIO"), 8, CRUD),
    ("COM", "COM_TIPO_COMPRA", "Tipos de compra", cat("COM_TIPO_COMPRA"), 9, CRUD),
    ("COM", "COM_PRIORIDAD", "Prioridades", cat("COM_PRIORIDAD"), 10, CRUD),
    ("INV", "INV_EXISTENCIA", "Existencias", "/inventario/existencias", 1, CONSULTA),
    ("INV", "INV_KARDEX", "Kardex", "/inventario/kardex", 2, CONSULTA),
    ("INV", "INV_MATERIAL", "Materiales", cat("INV_MATERIAL"), 3, CRUD),
    ("INV", "INV_FAMILIA_MATERIAL", "Familias de material", cat("INV_FAMILIA_MATERIAL"), 4, CRUD),
    ("INV", "INV_ALMACEN", "Almacenes", cat("INV_ALMACEN"), 5, CRUD),
    ("INV", "INV_TIPO_MOVIMIENTO", "Tipos de movimiento", cat("INV_TIPO_MOVIMIENTO"), 6, CRUD),
    ("PTO", "PTO_PRESUPUESTO", "Presupuesto", "/presupuesto/presupuestos", 1, CRUD),
    ("PTO", "PTO_DISPONIBLE", "Disponible presupuestal", "/presupuesto/disponible", 2, CONSULTA),
    ("PTO", "PTO_CUENTA_CONTABLE", "Cuentas contables", cat("PTO_CUENTA_CONTABLE"), 3, CRUD),
    ("PTO", "PTO_CENTRO_COSTO", "Centros de costos", cat("PTO_CENTRO_COSTO"), 4, CRUD),
    ("PTO", "PTO_USUARIO_CENTRO_COSTO", "Centros de costos por usuario", cat("PTO_USUARIO_CENTRO_COSTO"), 5, CRUD),
    ("PTO", "PTO_USUARIO_CUENTA", "Cuentas contables por usuario", cat("PTO_USUARIO_CUENTA"), 6, CRUD),
    ("GEN", "GEN_MONEDA", "Monedas", cat("GEN_MONEDA"), 1, CRUD),
    ("GEN", "GEN_TIPO_CAMBIO", "Tipos de cambio", cat("GEN_TIPO_CAMBIO"), 2, CRUD),
    ("GEN", "GEN_PAIS", "Países", cat("GEN_PAIS"), 3, CRUD),
    ("GEN", "GEN_ESTADO", "Estados", cat("GEN_ESTADO"), 4, CRUD),
    ("GEN", "GEN_TIPO_PROVEEDOR", "Tipos de proveedor", cat("GEN_TIPO_PROVEEDOR"), 5, CRUD),
    ("GEN", "GEN_UNIDAD_MEDIDA", "Unidades de medida", cat("GEN_UNIDAD_MEDIDA"), 6, CRUD),
    ("GEN", "GEN_CONDICION_PAGO", "Condiciones de pago", cat("GEN_CONDICION_PAGO"), 7, CRUD),
    ("GEN", "GEN_FORMA_PAGO", "Formas de pago", cat("GEN_FORMA_PAGO"), 8, CRUD),
    ("GEN", "GEN_BANCO", "Bancos", cat("GEN_BANCO"), 9, CRUD),
    ("GEN", "GEN_DEPARTAMENTO", "Departamentos", cat("GEN_DEPARTAMENTO"), 10, CRUD),
    ("GEN", "GEN_TIPO_UBICACION", "Tipos de ubicación", cat("GEN_TIPO_UBICACION"), 11, CRUD),
    ("GEN", "GEN_UBICACION", "Ubicaciones", cat("GEN_UBICACION"), 12, CRUD),
    ("GEN", "GEN_ESTATUS", "Estatus de documentos", cat("GEN_ESTATUS"), 13, CRUD),
    ("GEN", "GEN_FOLIO", "Folios", cat("GEN_FOLIO"), 14, CRUD),
    ("GEN", "GEN_PARAMETRO", "Parámetros", cat("GEN_PARAMETRO"), 15, CRUD),
    ("SEG", "SEG_USUARIO", "Usuarios", "/seguridad/usuarios", 1, CRUD),
    ("SEG", "SEG_PERFIL", "Perfiles", cat("SEG_PERFIL"), 2, CRUD),
    ("SEG", "SEG_USUARIO_PERFIL", "Usuarios por perfil", cat("SEG_USUARIO_PERFIL"), 3, CRUD),
    ("SEG", "SEG_PERFIL_PERMISO", "Permisos por perfil", "/seguridad/permisos-perfil", 4, MATRIZ),
    ("SEG", "SEG_VENTANA_PERMISO", "Permisos por ventana", "/seguridad/permisos-ventana", 5, MATRIZ),
    ("SEG", "SEG_VENTANA", "Ventanas", cat("SEG_VENTANA"), 6, CRUD),
    ("SEG", "SEG_PERMISO", "Permisos", cat("SEG_PERMISO"), 7, CRUD),
    ("SEG", "SEG_MODULO", "Módulos", cat("SEG_MODULO"), 8, CRUD),
]

CONSULTA_COMPRAS = {"COM_REQUISICION": ["CONSULTAR"], "COM_ORDEN_COMPRA": ["CONSULTAR"], "PTO_DISPONIBLE": ["CONSULTAR", "EXPORTAR"],
                    "INV_MATERIAL": ["CONSULTAR"], "COM_SERVICIO": ["CONSULTAR"], "COM_PROVEEDOR": ["CONSULTAR"]}

PERFILES = {  # clave: (nombre, descripcion, {ventana: [permisos]})
    "ADMIN": ("Administrador", "Acceso total al sistema", {}),
    "SOLICITANTE": ("Solicitante", "Captura requisiciones de sus centros de costos", {
        **CONSULTA_COMPRAS,
        "COM_REQUISICION": ["CONSULTAR", "ALTA", "MODIFICAR", "EXPORTAR", "CANCELAR"],
    }),
    "RESP_CC": ("Responsable de centro de costos", "Autoriza requisiciones y OC de sus centros de costos", {
        **CONSULTA_COMPRAS,
        "COM_REQUISICION": ["CONSULTAR", "ALTA", "MODIFICAR", "EXPORTAR", "AUTORIZAR", "RECHAZAR", "CANCELAR"],
        "COM_ORDEN_COMPRA": ["CONSULTAR", "EXPORTAR", "AUTORIZAR", "RECHAZAR"],
        "PTO_PRESUPUESTO": ["CONSULTAR", "EXPORTAR"],
    }),
    "COMPRADOR": ("Comprador", "Cotiza y genera órdenes de compra", {
        **CONSULTA_COMPRAS,
        "COM_REQUISICION": ["CONSULTAR", "MODIFICAR", "EXPORTAR"],
        "COM_ORDEN_COMPRA": ["CONSULTAR", "ALTA", "MODIFICAR", "EXPORTAR", "CANCELAR"],
        "COM_PROVEEDOR": CRUD, "COM_SERVICIO": CRUD, "INV_MATERIAL": CRUD,
        "GEN_TIPO_CAMBIO": ["CONSULTAR", "ALTA", "MODIFICAR"],
        "COM_ENTRADA_ALMACEN": ["CONSULTAR"], "COM_ENTRADA_SERVICIO": ["CONSULTAR"],
    }),
    "JEFE_COMPRAS": ("Jefe de compras", "Valida todas las órdenes de compra", {
        **CONSULTA_COMPRAS,
        "COM_REQUISICION": ["CONSULTAR", "MODIFICAR", "EXPORTAR", "CANCELAR"],
        "COM_ORDEN_COMPRA": FLUJO,
        "COM_PROVEEDOR": CRUD, "COM_SERVICIO": CRUD, "INV_MATERIAL": CRUD,
        "COM_NIVEL_AUTORIZACION": CRUD, "COM_NIVEL_AUTORIZACION_USUARIO": CRUD,
        "GEN_TIPO_CAMBIO": CRUD,
        "COM_ENTRADA_ALMACEN": ["CONSULTAR", "EXPORTAR"], "COM_ENTRADA_SERVICIO": ["CONSULTAR", "EXPORTAR"],
        "INV_EXISTENCIA": CONSULTA,
    }),
    "DIRECCION": ("Dirección general", "Autoriza órdenes de compra de monto alto", {
        **CONSULTA_COMPRAS,
        "COM_REQUISICION": ["CONSULTAR", "EXPORTAR", "AUTORIZAR", "RECHAZAR"],
        "COM_ORDEN_COMPRA": ["CONSULTAR", "EXPORTAR", "AUTORIZAR", "RECHAZAR", "CANCELAR"],
        "COM_ENTRADA_ALMACEN": CONSULTA, "COM_ENTRADA_SERVICIO": CONSULTA,
        "PTO_PRESUPUESTO": CRUD, "INV_EXISTENCIA": CONSULTA, "INV_KARDEX": CONSULTA,
    }),
    "ALMACEN": ("Almacenista", "Registra entradas de almacén y servicio", {
        "COM_ORDEN_COMPRA": ["CONSULTAR"],
        "COM_ENTRADA_ALMACEN": ENTRADA, "COM_ENTRADA_SERVICIO": ENTRADA,
        "INV_EXISTENCIA": CONSULTA, "INV_KARDEX": CONSULTA, "INV_MATERIAL": ["CONSULTAR"], "INV_ALMACEN": ["CONSULTAR"],
    }),
}

DEPARTAMENTOS = [("CAM", "Campo y cultivo"), ("PLA", "Planta extractora"), ("LOG", "Logística y transporte"),
                 ("MAN", "Mantenimiento"), ("ADM", "Administración y finanzas"), ("COM", "Compras"),
                 ("ALM", "Almacén"), ("DIR", "Dirección general")]

CONTRASENA_DEMO = "Palmax2026!"
USUARIOS = [  # usuario, nombre, correo, departamento, perfil
    ("admin", "Administrador del sistema", "admin@palmax.local", "ADM", "ADMIN"),
    ("jperez", "Juan Pérez", "jperez@palmax.local", "CAM", "SOLICITANTE"),
    ("mlopez", "María López", "mlopez@palmax.local", "CAM", "RESP_CC"),
    ("rgarcia", "Roberto García", "rgarcia@palmax.local", "PLA", "RESP_CC"),
    ("cramirez", "Carla Ramírez", "cramirez@palmax.local", "COM", "COMPRADOR"),
    ("lhernandez", "Luis Hernández", "lhernandez@palmax.local", "COM", "JEFE_COMPRAS"),
    ("amartinez", "Ana Martínez", "amartinez@palmax.local", "DIR", "DIRECCION"),
    ("ftorres", "Fernando Torres", "ftorres@palmax.local", "ALM", "ALMACEN"),
]

PAISES = [("MEX", "México"), ("USA", "Estados Unidos"), ("GTM", "Guatemala"), ("COL", "Colombia"), ("CRI", "Costa Rica"),
          ("HND", "Honduras"), ("BRA", "Brasil"), ("MYS", "Malasia"), ("IDN", "Indonesia"), ("ESP", "España"),
          ("DEU", "Alemania"), ("CHN", "China"), ("NLD", "Países Bajos")]

ESTADOS_MX = [("AGS", "Aguascalientes"), ("BC", "Baja California"), ("BCS", "Baja California Sur"), ("CAM", "Campeche"),
              ("CHP", "Chiapas"), ("CHH", "Chihuahua"), ("CDMX", "Ciudad de México"), ("COA", "Coahuila"), ("COL", "Colima"),
              ("DUR", "Durango"), ("GTO", "Guanajuato"), ("GRO", "Guerrero"), ("HGO", "Hidalgo"), ("JAL", "Jalisco"),
              ("MEX", "Estado de México"), ("MIC", "Michoacán"), ("MOR", "Morelos"), ("NAY", "Nayarit"), ("NL", "Nuevo León"),
              ("OAX", "Oaxaca"), ("PUE", "Puebla"), ("QRO", "Querétaro"), ("QR", "Quintana Roo"), ("SLP", "San Luis Potosí"),
              ("SIN", "Sinaloa"), ("SON", "Sonora"), ("TAB", "Tabasco"), ("TAM", "Tamaulipas"), ("TLX", "Tlaxcala"),
              ("VER", "Veracruz"), ("YUC", "Yucatán"), ("ZAC", "Zacatecas")]

TIPOS_PROVEEDOR = [("MAT", "Materiales"), ("SER", "Servicios"), ("TRA", "Transportista"),
                   ("AGR", "Fertilizantes y agroquímicos"), ("REF", "Refacciones y maquinaria"), ("EXT", "Proveedor extranjero")]

UNIDADES = [("PZA", "Pieza", "H87"), ("KG", "Kilogramo", "KGM"), ("TON", "Tonelada", "TNE"), ("LT", "Litro", "LTR"),
            ("M3", "Metro cúbico", "MTQ"), ("M", "Metro", "MTR"), ("CJA", "Caja", "XBX"), ("BTO", "Bulto", "XSA"),
            ("GAL", "Galón", "A76"), ("HR", "Hora", "HUR"), ("SER", "Servicio", "E48"), ("JGO", "Juego", "SET"),
            ("PAR", "Par", "PR"), ("JOR", "Jornal", "DAY"), ("HA", "Hectárea", "HAR")]

CONDICIONES_PAGO = [("CONT", "Contado", 0), ("C15", "Crédito 15 días", 15), ("C30", "Crédito 30 días", 30),
                    ("C45", "Crédito 45 días", 45), ("C60", "Crédito 60 días", 60)]
FORMAS_PAGO = [("TRANS", "Transferencia electrónica"), ("CHQ", "Cheque"), ("EFE", "Efectivo"), ("TDC", "Tarjeta corporativa")]
BANCOS = [("BBVA", "BBVA México"), ("BANORTE", "Banorte"), ("SANTANDER", "Santander"), ("BANAMEX", "Banamex"),
          ("HSBC", "HSBC"), ("SCOTIA", "Scotiabank"), ("BAJIO", "BanBajío"), ("INBURSA", "Inbursa")]

TIPOS_UBICACION = [("PLANTACION", "Plantación"), ("EXTRACTORA", "Planta extractora"), ("VIVERO", "Vivero"),
                   ("OFICINA", "Oficinas"), ("BODEGA", "Bodega")]
UBICACIONES = [  # clave, nombre, tipo, estado, direccion
    ("PLT-01", "Plantación Palenque", "PLANTACION", "CHP", "Carretera Palenque - Catazajá km 12, Palenque, Chis."),
    ("PLT-02", "Plantación Tenosique", "PLANTACION", "TAB", "Ejido Usumacinta, Tenosique, Tab."),
    ("EXT-01", "Planta extractora Palenque", "EXTRACTORA", "CHP", "Carretera Palenque - Catazajá km 15, Palenque, Chis."),
    ("VIV-01", "Vivero de palma", "VIVERO", "CHP", "Predio El Naranjo, Palenque, Chis."),
    ("OFC-01", "Oficinas corporativas", "OFICINA", "TAB", "Av. Paseo Tabasco 1203, Villahermosa, Tab."),
]

PARAMETROS = [
    ("COM_COTIZACIONES_MINIMAS", "Cotizaciones mínimas por requisición", "3", "Número de cotizaciones requeridas para autorizar una requisición"),
    ("PTO_BLOQUEAR_EXCEDENTE", "Bloquear documentos sin presupuesto", "0", "1 = bloquea requisiciones/OC que excedan el disponible; 0 = solo advierte"),
    ("PTO_PERIODO_VALIDACION", "Periodo de validación presupuestal", "ANUAL", "ANUAL o MENSUAL"),
    ("EMPRESA_NOMBRE", "Razón social", "Palmax, S.A. de C.V.", "Se imprime en los documentos"),
    ("EMPRESA_RFC", "RFC de la empresa", "PAL150101AB1", "Se imprime en los documentos"),
    ("EMPRESA_DIRECCION", "Domicilio fiscal", "Av. Paseo Tabasco 1203, Villahermosa, Tabasco, C.P. 86040", "Se imprime en los documentos"),
]

ESTATUS = [  # documento, clave, nombre, color, orden
    ("REQ", "PENDIENTE", "Pendiente", "amber", 1), ("REQ", "AUTORIZADA", "Autorizada", "blue", 2),
    ("REQ", "PARCIAL", "Parcial", "indigo", 3), ("REQ", "COMPLETA", "Completa", "green", 4),
    ("REQ", "CANCELADA", "Cancelada", "gray", 5), ("REQ", "RECHAZADA", "Rechazada", "red", 6),
    ("OC", "PENDIENTE", "Pendiente", "amber", 1), ("OC", "AUTORIZADA", "Autorizada", "blue", 2),
    ("OC", "PARCIAL", "Parcial", "indigo", 3), ("OC", "COMPLETA", "Completa", "green", 4),
    ("OC", "CANCELADA", "Cancelada", "gray", 5), ("OC", "RECHAZADA", "Rechazada", "red", 6),
    ("AUT", "PENDIENTE", "Pendiente", "amber", 1), ("AUT", "AUTORIZADA", "Autorizada", "green", 2),
    ("AUT", "RECHAZADA", "Rechazada", "red", 3),
    ("ENT", "REGISTRADA", "Registrada", "green", 1), ("ENT", "CANCELADA", "Cancelada", "gray", 2),
]

FOLIOS = [("REQ", "Requisiciones", "REQ-"), ("OC", "Órdenes de compra", "OC-"),
          ("ENTA", "Entradas de almacén", "EA-"), ("ENTS", "Entradas de servicio", "ES-")]

TIPOS_COMPRA = [("MAT", "Materiales"), ("SER", "Servicios")]
PRIORIDADES = [("NORMAL", "Normal", 1), ("ALTA", "Alta", 2), ("URGENTE", "Urgente", 3)]
TIPOS_MOVIMIENTO = [("ENT_COMPRA", "Entrada por compra", 1), ("CAN_ENT_COMPRA", "Cancelación de entrada por compra", -1),
                    ("SAL_CONSUMO", "Salida por consumo", -1), ("AJU_ENT", "Ajuste de entrada", 1), ("AJU_SAL", "Ajuste de salida", -1)]

CUENTAS = [  # cuenta, nombre, padre, afectable
    ("5000", "Costos de producción", None, False),
    ("5100", "Cultivo de palma", "5000", False),
    ("5101", "Fertilizantes", "5100", True),
    ("5102", "Agroquímicos", "5100", True),
    ("5103", "Mano de obra contratada en campo", "5100", True),
    ("5104", "Herramientas y equipo menor", "5100", True),
    ("5200", "Transporte de fruta", "5000", False),
    ("5201", "Combustibles y lubricantes", "5200", True),
    ("5202", "Fletes de racimos de fruta fresca", "5200", True),
    ("5203", "Refacciones de vehículos", "5200", True),
    ("5300", "Proceso de extracción", "5000", False),
    ("5301", "Insumos de proceso", "5300", True),
    ("5302", "Refacciones de planta", "5300", True),
    ("5303", "Mantenimiento de planta", "5300", True),
    ("6000", "Gastos de operación", None, False),
    ("6101", "Papelería y consumibles", "6000", True),
    ("6102", "Equipo de protección personal", "6000", True),
    ("6103", "Servicios profesionales", "6000", True),
    ("6104", "Mantenimiento de instalaciones", "6000", True),
]

CENTROS = [  # clave, nombre, responsable, departamento, ubicacion
    ("CC-CUL01", "Cultivo Plantación Palenque", "mlopez", "CAM", "PLT-01"),
    ("CC-CUL02", "Cultivo Plantación Tenosique", "mlopez", "CAM", "PLT-02"),
    ("CC-TRA", "Transporte de fruta", "rgarcia", "LOG", "EXT-01"),
    ("CC-EXT", "Planta extractora", "rgarcia", "PLA", "EXT-01"),
    ("CC-MAN", "Mantenimiento industrial", "rgarcia", "MAN", "EXT-01"),
    ("CC-ADM", "Administración", "amartinez", "ADM", "OFC-01"),
]

ASIGNACIONES = {  # usuario: (centros, cuentas)
    "jperez": (["CC-CUL01", "CC-CUL02", "CC-TRA"], ["5101", "5102", "5103", "5104", "5201", "5202", "5203", "6102"]),
    "mlopez": (["CC-CUL01", "CC-CUL02"], ["5101", "5102", "5103", "5104", "6102", "6103"]),
    "rgarcia": (["CC-TRA", "CC-EXT", "CC-MAN"], ["5201", "5202", "5203", "5301", "5302", "5303", "6102", "6104"]),
    "amartinez": (["CC-ADM"], ["6101", "6103", "6104"]),
}

PRESUPUESTO = [  # centro, cuenta, monto anual
    ("CC-CUL01", "5101", 2_400_000), ("CC-CUL01", "5102", 900_000), ("CC-CUL01", "5103", 1_800_000), ("CC-CUL01", "5104", 240_000),
    ("CC-CUL01", "6102", 120_000), ("CC-CUL02", "5101", 1_500_000), ("CC-CUL02", "5102", 600_000), ("CC-CUL02", "5103", 1_200_000),
    ("CC-TRA", "5201", 3_600_000), ("CC-TRA", "5202", 2_400_000), ("CC-TRA", "5203", 480_000),
    ("CC-EXT", "5301", 1_200_000), ("CC-EXT", "5302", 1_800_000), ("CC-EXT", "6102", 180_000),
    ("CC-MAN", "5302", 900_000), ("CC-MAN", "5303", 1_500_000), ("CC-MAN", "6104", 600_000),
    ("CC-ADM", "6101", 96_000), ("CC-ADM", "6103", 480_000),
]

FAMILIAS = [("FER", "Fertilizantes"), ("AGQ", "Agroquímicos"), ("HER", "Herramientas"), ("CYL", "Combustibles y lubricantes"),
            ("REF", "Refacciones"), ("INS", "Insumos de proceso"), ("EPP", "Equipo de protección personal"), ("PAP", "Papelería")]

MATERIALES = [  # clave, nombre, familia, unidad, cuenta, stock minimo
    ("FER-001", "Urea 46% N (bulto 50 kg)", "FER", "BTO", "5101", 100),
    ("FER-002", "Cloruro de potasio KCl 60% (bulto 50 kg)", "FER", "BTO", "5101", 100),
    ("FER-003", "Sulfato de magnesio (bulto 25 kg)", "FER", "BTO", "5101", 50),
    ("FER-004", "Bórax 11% B (bulto 25 kg)", "FER", "BTO", "5101", 20),
    ("AGQ-001", "Glifosato 363 g/L", "AGQ", "LT", "5102", 200),
    ("AGQ-002", "Cipermetrina 200 g/L", "AGQ", "LT", "5102", 40),
    ("HER-001", "Cuchillo malayo para cosecha", "HER", "PZA", "5104", 20),
    ("HER-002", "Chuza de cosecha", "HER", "PZA", "5104", 20),
    ("HER-003", "Carretilla de 6 ft³", "HER", "PZA", "5104", 5),
    ("CYL-001", "Diésel", "CYL", "LT", "5201", 5000),
    ("CYL-002", "Aceite de motor 15W-40", "CYL", "LT", "5201", 200),
    ("REF-001", "Llanta para tractor 18.4-30", "REF", "PZA", "5203", 4),
    ("REF-002", "Rodamiento SKF 22220 E", "REF", "PZA", "5302", 6),
    ("REF-003", "Tornillo para prensa de extracción", "REF", "JGO", "5302", 1),
    ("INS-001", "Químico para tratamiento de agua de caldera", "INS", "KG", "5301", 100),
    ("EPP-001", "Casco de seguridad", "EPP", "PZA", "6102", 30),
    ("EPP-002", "Guantes de carnaza", "EPP", "PAR", "6102", 100),
    ("EPP-003", "Botas de hule", "EPP", "PAR", "6102", 50),
    ("PAP-001", "Papel bond carta (caja 10 paquetes)", "PAP", "CJA", "6101", 5),
]

SERVICIOS = [  # clave, nombre, unidad, cuenta
    ("SER-001", "Aplicación de fertilizante (jornal)", "JOR", "5103"),
    ("SER-002", "Poda y limpieza de plantación", "HA", "5103"),
    ("SER-003", "Flete de racimos de fruta fresca (RFF)", "TON", "5202"),
    ("SER-004", "Mantenimiento preventivo de caldera", "SER", "5303"),
    ("SER-005", "Análisis foliar y de suelos", "SER", "6103"),
    ("SER-006", "Mantenimiento de instalaciones", "SER", "6104"),
]

ALMACENES = [("ALM-PLT", "Almacén Plantación Palenque", "PLT-01", "ftorres"),
             ("ALM-EXT", "Almacén Planta Extractora", "EXT-01", "ftorres")]

PROVEEDORES = [  # clave, razon social, comercial, rfc, tipo, pais, estado, ciudad, moneda, condicion, forma, correo
    ("PRV-001", "Fertilizantes del Sureste, S.A. de C.V.", "FertiSur", "FSU0503157K2", "AGR", "MEX", "TAB", "Villahermosa", "MXN", "C30", "TRANS", "ventas@fertisur.mx"),
    ("PRV-002", "Agroquímicos y Semillas de Chiapas, S.A. de C.V.", "AgroChiapas", "ASC1011223H4", "AGR", "MEX", "CHP", "Tuxtla Gutiérrez", "MXN", "C30", "TRANS", "contacto@agrochiapas.mx"),
    ("PRV-003", "Refacciones Industriales del Golfo, S.A. de C.V.", "RIGSA", "RIG0809045P1", "REF", "MEX", "VER", "Coatzacoalcos", "MXN", "C45", "TRANS", "ventas@rigsa.mx"),
    ("PRV-004", "Combustibles de Palenque, S.A. de C.V.", "Gasolinera Palenque", "CPA1207302Q8", "MAT", "MEX", "CHP", "Palenque", "MXN", "C15", "TRANS", "facturas@compal.mx"),
    ("PRV-005", "Transportes Usumacinta, S.A. de C.V.", "TUSA", "TUS0601106M3", "TRA", "MEX", "TAB", "Tenosique", "MXN", "C30", "TRANS", "operaciones@tusa.mx"),
    ("PRV-006", "Servicios Industriales de Calderas, S.C.", "SICAL", "SIC1503028T5", "SER", "MEX", "TAB", "Villahermosa", "MXN", "C30", "TRANS", "servicio@sical.mx"),
    ("PRV-007", "Palm Mill Equipment Sdn. Bhd.", "PME", "XEXX010101000", "EXT", "MYS", None, "Kuala Lumpur", "USD", "CONT", "TRANS", "sales@palmmill.example"),
    ("PRV-008", "Ferretería y EPP La Selva, S.A. de C.V.", "La Selva", "FLS1902143B7", "MAT", "MEX", "CHP", "Palenque", "MXN", "CONT", "TRANS", "ventas@laselva.mx"),
]

NIVELES_AUTORIZACION = [  # clave, nombre, orden, min, max, por centro de costos, usuarios
    ("JEFE_COMPRAS", "Validación del jefe de compras", 1, 0, None, False, ["lhernandez"]),
    ("RESP_CC", "Responsable del centro de costos", 2, "10000.01", "100000.00", True, []),
    ("DIR_GEN", "Dirección general", 3, "100000.01", None, False, ["amartinez"]),
]

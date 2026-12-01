"""Datos de demostración del módulo de compras.

Genera requisiciones, cotizaciones, órdenes de compra, autorizaciones y entradas
usando la API real (mismas reglas de negocio, folios, inventario PEPS y bitácora),
de modo que todas las ventanas de compras e inventario muestren información en
todos los estatus posibles.

Uso:  python -m app.seed --demo   (solo carga si aún no hay requisiciones)
"""
from collections import defaultdict
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models as m
from .datos import CONTRASENA_DEMO

D = lambda dia: date(2026, 11, dia)  # noqa: E731  (noviembre 2026: hay tipo de cambio cargado)


def pdf_cotizacion(proveedor: str, folio: str, importe: float) -> bytes:
    """PDF mínimo de una página con los datos de la cotización."""
    texto = [f"COTIZACION - {proveedor}", f"Referencia: {folio}", f"Importe total: ${importe:,.2f}",
             "Vigencia: 15 dias. Precios sujetos a existencia.", "Documento de demostracion - Palmax ERP"]
    contenido = "BT /F1 14 Tf 60 760 Td " + " ".join(
        f"({t.encode('ascii', 'ignore').decode()}) Tj 0 -24 Td" for t in texto) + " ET"
    objetos = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(contenido)} >>\nstream\n{contenido}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    salida, offsets = "%PDF-1.4\n", []
    for i, obj in enumerate(objetos, start=1):
        offsets.append(len(salida.encode("latin-1")))
        salida += f"{i} 0 obj\n{obj}\nendobj\n"
    xref = len(salida.encode("latin-1"))
    salida += f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n" + "".join(f"{o:010d} 00000 n \n" for o in offsets)
    salida += f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    return salida.encode("latin-1")


class Demo:
    def __init__(self, db: Session):
        from fastapi.testclient import TestClient

        from ..main import app

        self.db = db
        self.c = TestClient(app)
        self.tokens: dict[str, dict] = {}

    # ----------------------------------------------------------- utilidades
    def h(self, usuario: str) -> dict:
        if usuario not in self.tokens:
            r = self.c.post("/api/auth/login", json={"usuario": usuario, "contrasena": CONTRASENA_DEMO})
            r.raise_for_status()
            self.tokens[usuario] = {"Authorization": f"Bearer {r.json()['token']}"}
        return self.tokens[usuario]

    def llamar(self, usuario: str, metodo: str, ruta: str, **kw):
        r = self.c.request(metodo, ruta, headers=self.h(usuario), **kw)
        if r.status_code >= 400:
            raise RuntimeError(f"{metodo} {ruta} ({usuario}): {r.status_code} {r.text}")
        return r.json()

    def id(self, modelo, valor, campo="vchClave"):
        pk = modelo.__table__.primary_key.columns.values()[0].key
        return getattr(self.db.scalars(select(modelo).where(getattr(modelo, campo) == valor)).one(), pk)

    # ----------------------------------------------------------- documentos
    def requisicion(self, usuario, dia, tipo, cc, ubicacion, partidas, justificacion, prioridad="NORMAL",
                    moneda="MXN", requerida=10):
        es_mat = tipo == "MAT"
        cuerpo = {
            "dteFecha": str(D(dia)), "dteFechaRequerida": str(D(dia) + timedelta(days=requerida)),
            "intCOMTipoCompraLink": self.id(m.COMTipoCompra, tipo), "intCOMPrioridadLink": self.id(m.COMPrioridad, prioridad),
            "intPTOCentroCostoLink": self.id(m.PTOCentroCosto, cc), "intGENUbicacionLink": self.id(m.GENUbicacion, ubicacion),
            "intGENMonedaLink": self.id(m.GENMoneda, moneda), "vchJustificacion": justificacion,
            "partidas": [{
                ("intINVMaterialLink" if es_mat else "intCOMServicioLink"): self.id(m.INVMaterial if es_mat else m.COMServicio, art),
                "intPTOCuentaContableLink": self.id(m.PTOCuentaContable, cta, "vchCuenta"),
                "decCantidad": cant, "decPrecioEstimado": precio, "vchDescripcion": desc,
            } for art, cta, cant, precio, desc in partidas],
        }
        r = self.llamar(usuario, "POST", "/api/requisiciones", json=cuerpo)
        return {"id": r["id"], "folio": r["folio"], "dia": dia, "moneda": moneda,
                "total": sum(p[2] * p[3] for p in partidas)}

    def cotizaciones(self, usuario, req, proveedores, seleccionar=0, archivos=True):
        ids = []
        for i, (prov, factor, dias) in enumerate(proveedores):
            importe = round(req["total"] * factor, 2)
            nombre_prov = self.db.scalars(select(m.COMMastProveedor).where(m.COMMastProveedor.vchClave == prov)).one().vchRazonSocial
            files = None
            if archivos:
                files = {"archivo": (f"cotizacion_{prov.lower()}_{req['folio'].lower()}.pdf",
                                     pdf_cotizacion(nombre_prov, req["folio"], importe), "application/pdf")}
            r = self.llamar(usuario, "POST", f"/api/requisiciones/{req['id']}/cotizaciones", files=files, data={
                "intCOMMastProveedorLink": self.id(m.COMMastProveedor, prov), "dteFecha": str(D(req["dia"])),
                "intGENMonedaLink": self.id(m.GENMoneda, req["moneda"]), "decImporte": str(importe),
                "intDiasEntrega": str(dias), "vchCondiciones": "Precios más IVA. Entrega en sitio.",
            })
            ids.append(r["id"])
        if seleccionar is not None:
            self.llamar(usuario, "POST", f"/api/requisiciones/{req['id']}/cotizaciones/{ids[seleccionar]}/seleccionar")
        req["cotizaciones"] = ids
        return ids

    def autorizar_req(self, usuario, req, comentario=None):
        self.llamar(usuario, "POST", f"/api/requisiciones/{req['id']}/autorizar", json={"motivo": comentario})

    def partidas_req(self, req):
        return self.llamar("admin", "GET", f"/api/requisiciones/{req['id']}")["partidas"]

    def orden(self, usuario, dia, req, proveedor, precios, cotizacion=0, cantidades=None, moneda="MXN", condicion="C30",
              iva=16, ret_iva=0, ret_isr=0, solo=None, observaciones=None, entrega=7):
        """precios: lista paralela a las partidas de la requisición; solo: índices de partidas a incluir."""
        dets = self.partidas_req(req)
        partidas = []
        for i, d in enumerate(dets):
            if solo is not None and i not in solo:
                continue
            cant = cantidades[i] if cantidades else float(d["decCantidad"]) - float(d["decCantidadOrdenada"])
            partidas.append({"intCOMDetRequisicionLink": d["intCOMDetRequisicionKey"], "decCantidad": cant,
                             "decPrecioUnitario": precios[i], "decTasaIVA": iva, "decTasaRetencionIVA": ret_iva,
                             "decTasaRetencionISR": ret_isr})
        req_db = self.db.get(m.COMMastRequisicion, req["id"])
        cuerpo = {
            "dteFecha": str(D(dia)), "dteFechaEntrega": str(D(dia) + timedelta(days=entrega)),
            "intCOMMastProveedorLink": self.id(m.COMMastProveedor, proveedor), "intGENMonedaLink": self.id(m.GENMoneda, moneda),
            "intGENCondicionPagoLink": self.id(m.GENCondicionPago, condicion), "intGENFormaPagoLink": self.id(m.GENFormaPago, "TRANS"),
            "intGENUbicacionLink": req_db.intGENUbicacionLink, "intCOMDetRequisicionCotizacionLink": req["cotizaciones"][cotizacion],
            "vchObservaciones": observaciones, "partidas": partidas,
        }
        r = self.llamar(usuario, "POST", "/api/ordenes-compra", json=cuerpo)
        return {"id": r["id"], "folio": r["folio"], "dia": dia}

    def autorizar_oc(self, oc, *usuarios):
        for u in usuarios:
            self.llamar(u, "POST", f"/api/ordenes-compra/{oc['id']}/autorizar", json={"motivo": None})

    def entrada(self, usuario, dia, oc, valores, almacen=None, factura=None, remision=None):
        """valores: {índice de partida: cantidad (MAT) o % de avance (SER)}"""
        det = self.llamar("admin", "GET", f"/api/ordenes-compra/{oc['id']}")
        es_ser = det["tipo"] == "Servicios"
        partidas = [{"intCOMDetOrdenCompraLink": det["partidas"][i]["intCOMDetOrdenCompraKey"],
                     ("decPorcentajeAvance" if es_ser else "decCantidad"): v} for i, v in valores.items()]
        cuerpo = {"intCOMMastOrdenCompraLink": oc["id"], "dteFecha": str(D(dia)), "vchFactura": factura, "vchRemision": remision,
                  "intINVAlmacenLink": self.id(m.INVAlmacen, almacen) if almacen else None, "partidas": partidas}
        return self.llamar(usuario, "POST", "/api/entradas", json=cuerpo)

    # ------------------------------------------------------------ escenarios
    def cargar(self):
        COT3 = [("PRV-001", 0.97, 5), ("PRV-002", 1.03, 7), ("PRV-008", 1.06, 4)]

        # 1. Fertilización Palenque: OC > $100k, autorizada por dirección y recibida completa -> COMPLETA
        r1 = self.requisicion("jperez", 3, "MAT", "CC-CUL01", "PLT-01", [
            ("FER-001", "5101", 200, 650, "Urea para fertilización de lotes 1 al 8"),
            ("FER-002", "5101", 100, 800, "Cloruro de potasio para lotes 1 al 8"),
        ], "Programa de fertilización del primer ciclo 2027 en Plantación Palenque", "ALTA")
        self.cotizaciones("jperez", r1, COT3)
        self.autorizar_req("mlopez", r1, "Conforme al programa de fertilización")
        oc1 = self.orden("cramirez", 5, r1, "PRV-001", [630, 785], observaciones="Entregar en bodega de la plantación")
        self.autorizar_oc(oc1, "lhernandez", "amartinez")
        self.entrada("ftorres", 10, oc1, {0: 120, 1: 100}, "ALM-PLT", "FSU-A-10234", "R-5521")
        self.entrada("ftorres", 13, oc1, {0: 80}, "ALM-PLT", "FSU-A-10288", "R-5560")

        # 2. Agroquímicos Tenosique: CC responsable, entrada parcial -> PARCIAL
        r2 = self.requisicion("jperez", 4, "MAT", "CC-CUL02", "PLT-02", [
            ("AGQ-001", "5102", 300, 150, "Control de malezas en círculos de palma"),
            ("AGQ-002", "5102", 40, 390, "Control de plagas (Opsiphanes)"),
        ], "Control fitosanitario noviembre-diciembre")
        self.cotizaciones("jperez", r2, [("PRV-002", 0.95, 3), ("PRV-001", 1.02, 6), ("PRV-008", 1.08, 2)])
        self.autorizar_req("mlopez", r2)
        oc2 = self.orden("cramirez", 6, r2, "PRV-002", [145, 380])
        self.autorizar_oc(oc2, "lhernandez", "mlopez")
        self.entrada("ftorres", 12, oc2, {0: 200}, "ALM-PLT", "ASC-7781")

        # 3. Equipo de protección personal planta: autorizada, sin entradas -> AUTORIZADA
        r3 = self.requisicion("rgarcia", 6, "MAT", "CC-EXT", "EXT-01", [
            ("EPP-001", "6102", 30, 185, "Cascos clase E"),
            ("EPP-002", "6102", 120, 48, "Guantes de carnaza para área de esterilización"),
            ("EPP-003", "6102", 50, 230, "Botas de hule con casquillo"),
        ], "Reposición de EPP para personal de planta extractora")
        self.cotizaciones("rgarcia", r3, [("PRV-008", 0.96, 2), ("PRV-001", 1.05, 5), ("PRV-002", 1.09, 5)])
        self.autorizar_req("rgarcia", r3)
        oc3 = self.orden("cramirez", 8, r3, "PRV-008", [180, 45, 220], condicion="CONT")
        self.autorizar_oc(oc3, "lhernandez", "rgarcia")
        ent = self.entrada("ftorres", 15, oc3, {2: 50}, "ALM-EXT", "LS-3301")
        self.llamar("ftorres", "POST", f"/api/entradas/{ent['id']}/cancelar",
                    json={"motivo": "Las botas recibidas no tienen casquillo; se devolvieron al proveedor."})

        # 4. Diésel para transporte de fruta: > $100k, validada por compras, espera a dirección -> PENDIENTE
        r4 = self.requisicion("jperez", 17, "MAT", "CC-TRA", "EXT-01", [
            ("CYL-001", "5201", 8000, 24.8, "Diésel para tractocamiones de acarreo de RFF"),
        ], "Consumo estimado de diésel para la segunda quincena de noviembre", "URGENTE", requerida=3)
        self.cotizaciones("jperez", r4, [("PRV-004", 0.99, 1), ("PRV-008", 1.04, 2), ("PRV-003", 1.07, 3)])
        self.autorizar_req("rgarcia", r4)
        oc4 = self.orden("cramirez", 18, r4, "PRV-004", [24.5], condicion="C15", entrega=2)
        self.autorizar_oc(oc4, "lhernandez")

        # 5. Refacciones importadas en USD para la prensa: recepción parcial -> PARCIAL
        r5 = self.requisicion("rgarcia", 7, "MAT", "CC-MAN", "EXT-01", [
            ("REF-003", "5302", 1, 9800, "Tornillo de prensa modelo P-15, juego completo"),
            ("REF-002", "5302", 6, 270, "Rodamientos para digestor"),
        ], "Mantenimiento mayor de prensa de extracción antes de temporada alta", "ALTA", moneda="USD", requerida=30)
        self.cotizaciones("rgarcia", r5, [("PRV-007", 0.98, 30), ("PRV-003", 1.04, 45), ("PRV-002", 1.12, 60)])
        self.autorizar_req("rgarcia", r5, "Indispensable para temporada alta")
        oc5 = self.orden("cramirez", 9, r5, "PRV-007", [9500, 260], moneda="USD", condicion="CONT", entrega=30)
        self.autorizar_oc(oc5, "lhernandez", "amartinez")
        self.entrada("ftorres", 24, oc5, {1: 6}, "ALM-EXT", "PME-INV-2211")

        # 6. Herramientas de cosecha: OC rechazada por el jefe de compras -> RECHAZADA (la requisición vuelve a Autorizada)
        r6 = self.requisicion("jperez", 10, "MAT", "CC-CUL01", "PLT-01", [
            ("HER-001", "5104", 20, 350, "Cuchillo malayo con mango de 4 m"),
            ("HER-002", "5104", 20, 280, "Chuza para palma joven"),
            ("HER-003", "5104", 5, 1450, "Carretilla reforzada"),
        ], "Herramienta para cuadrillas de cosecha")
        self.cotizaciones("jperez", r6, [("PRV-008", 1.0, 3), ("PRV-001", 1.06, 6), ("PRV-002", 1.11, 6)])
        self.autorizar_req("mlopez", r6)
        oc6 = self.orden("cramirez", 11, r6, "PRV-008", [360, 290, 2150])
        self.llamar("lhernandez", "POST", f"/api/ordenes-compra/{oc6['id']}/rechazar",
                    json={"motivo": "Precio de carretillas 48% arriba de lo cotizado. Renegociar con el proveedor."})

        # 7. Lubricantes y llantas: OC de llantas pendiente del jefe de compras; aceite sin ordenar -> requisición PARCIAL
        r7 = self.requisicion("jperez", 14, "MAT", "CC-TRA", "EXT-01", [
            ("CYL-002", "5201", 200, 95, "Aceite 15W-40 para flotilla"),
            ("REF-001", "5203", 4, 8500, "Llantas traseras para tractor de acarreo"),
        ], "Mantenimiento de flotilla de transporte de fruta")
        self.cotizaciones("jperez", r7, [("PRV-003", 0.98, 5), ("PRV-004", 1.0, 2), ("PRV-008", 1.07, 4)])
        self.autorizar_req("rgarcia", r7)
        self.orden("cramirez", 16, r7, "PRV-003", [0, 8350], solo=[1], condicion="C45")

        # 8. OC cancelada: aceite para planta -> CANCELADA
        r8 = self.requisicion("rgarcia", 12, "MAT", "CC-EXT", "EXT-01", [
            ("INS-001", "5301", 400, 62, "Tratamiento de agua para caldera"),
        ], "Insumo de proceso para caldera")
        self.cotizaciones("rgarcia", r8, [("PRV-003", 1.0, 5), ("PRV-002", 1.04, 8), ("PRV-001", 1.09, 8)])
        self.autorizar_req("rgarcia", r8)
        oc8 = self.orden("cramirez", 13, r8, "PRV-003", [61])
        self.autorizar_oc(oc8, "lhernandez", "rgarcia")
        self.llamar("cramirez", "POST", f"/api/ordenes-compra/{oc8['id']}/cancelar",
                    json={"motivo": "El proveedor no tiene existencia; se volverá a cotizar."})

        # 9. Monto menor a $10,000: solo jefe de compras, recibida -> COMPLETA
        r9 = self.requisicion("jperez", 18, "MAT", "CC-CUL01", "PLT-01", [
            ("EPP-002", "6102", 60, 45, "Guantes para cuadrilla de cosecha"),
        ], "Reposición de guantes")
        self.cotizaciones("jperez", r9, [("PRV-008", 1.0, 1), ("PRV-001", 1.08, 4), ("PRV-002", 1.12, 4)], archivos=False)
        self.autorizar_req("mlopez", r9)
        oc9 = self.orden("cramirez", 19, r9, "PRV-008", [44], condicion="CONT")
        self.autorizar_oc(oc9, "lhernandez")
        self.entrada("ftorres", 21, oc9, {0: 60}, "ALM-PLT", "LS-3398")

        # 10. Requisiciones pendientes de autorizar (aparecen en la bandeja del responsable)
        r10 = self.requisicion("jperez", 25, "MAT", "CC-CUL02", "PLT-02", [
            ("FER-003", "5101", 80, 420, "Sulfato de magnesio para corrección de deficiencias"),
            ("FER-004", "5101", 30, 690, "Bórax para lotes con deficiencia de boro"),
        ], "Corrección nutricional según análisis foliar", "ALTA")
        self.cotizaciones("jperez", r10, COT3)
        r11 = self.requisicion("mlopez", 26, "MAT", "CC-CUL01", "PLT-01", [
            ("EPP-001", "6102", 25, 185, "Cascos para cuadrillas de cosecha"),
        ], "Reposición de cascos de seguridad")
        self.cotizaciones("mlopez", r11, [("PRV-008", 1.0, 2), ("PRV-001", 1.1, 5)], seleccionar=None, archivos=False)

        # 11. Requisición rechazada y requisición cancelada
        r12 = self.requisicion("jperez", 20, "MAT", "CC-CUL01", "PLT-01", [
            ("HER-003", "5104", 10, 1450, "Carretillas adicionales"),
        ], "Carretillas para nueva cuadrilla")
        self.cotizaciones("jperez", r12, COT3, archivos=False)
        self.llamar("mlopez", "POST", f"/api/requisiciones/{r12['id']}/rechazar",
                    json={"motivo": "No está considerada una nueva cuadrilla en el presupuesto 2026."})
        r13 = self.requisicion("jperez", 21, "MAT", "CC-TRA", "EXT-01", [
            ("CYL-001", "5201", 3000, 24.8, "Diésel"),
        ], "Diésel adicional")
        self.llamar("jperez", "POST", f"/api/requisiciones/{r13['id']}/cancelar",
                    json={"motivo": "Duplicada con la requisición de diésel de la segunda quincena."})

        # ---------------------------------------------------------- servicios
        COT_TR = [("PRV-005", 0.98, 1), ("PRV-004", 1.05, 2), ("PRV-003", 1.1, 3)]
        # 12. Flete de RFF con retención de IVA 4%: avance 40% + 35% -> PARCIAL
        r14 = self.requisicion("jperez", 3, "SER", "CC-TRA", "PLT-01", [
            ("SER-003", "5202", 1200, 185, "Acarreo de racimos de fruta fresca de Plantación Palenque a extractora"),
        ], "Flete de RFF del mes de noviembre", "ALTA", requerida=27)
        self.cotizaciones("jperez", r14, COT_TR)
        self.autorizar_req("rgarcia", r14)
        oc14 = self.orden("cramirez", 4, r14, "PRV-005", [180], ret_iva=4, entrega=26)
        self.autorizar_oc(oc14, "lhernandez", "amartinez")
        self.entrada("ftorres", 15, oc14, {0: 40}, factura="TUSA-15880")
        self.entrada("ftorres", 29, oc14, {0: 35}, factura="TUSA-16012")

        # 13. Mantenimiento de caldera: recibido al 100% -> COMPLETA
        r15 = self.requisicion("rgarcia", 5, "SER", "CC-MAN", "EXT-01", [
            ("SER-004", "5303", 1, 85000, "Mantenimiento preventivo anual de caldera de 25 t/h"),
        ], "Mantenimiento programado de caldera")
        self.cotizaciones("rgarcia", r15, [("PRV-006", 0.97, 10), ("PRV-003", 1.06, 15), ("PRV-002", 1.15, 20)])
        self.autorizar_req("rgarcia", r15)
        oc15 = self.orden("cramirez", 7, r15, "PRV-006", [82500])
        self.autorizar_oc(oc15, "lhernandez", "rgarcia")
        self.entrada("ftorres", 14, oc15, {0: 50}, factura="SICAL-0912")
        self.entrada("ftorres", 22, oc15, {0: 50}, factura="SICAL-0950")

        # 14. Análisis foliar: OC pendiente de validación del jefe de compras -> PENDIENTE
        r16 = self.requisicion("mlopez", 19, "SER", "CC-CUL01", "PLT-01", [
            ("SER-005", "6103", 1, 18500, "Muestreo y análisis foliar de 40 lotes"),
        ], "Análisis anual de nutrición de la plantación")
        self.cotizaciones("mlopez", r16, [("PRV-002", 0.98, 15), ("PRV-001", 1.07, 20), ("PRV-006", 1.15, 20)])
        self.autorizar_req("mlopez", r16)
        self.orden("cramirez", 23, r16, "PRV-002", [18000])

        # 15. Servicio pendiente de autorizar
        r17 = self.requisicion("jperez", 27, "SER", "CC-CUL02", "PLT-02", [
            ("SER-001", "5103", 150, 350, "Jornales para aplicación de fertilizante"),
            ("SER-002", "5103", 40, 1200, "Poda y limpieza de 40 ha"),
        ], "Labores culturales de diciembre en Plantación Tenosique", requerida=15)
        self.cotizaciones("jperez", r17, [("PRV-005", 1.0, 3), ("PRV-006", 1.06, 5), ("PRV-002", 1.12, 5)], archivos=False)

        self.ajustar_fechas()

    # ------------------------------------------------- fechas de bitácora
    def ajustar_fechas(self):
        """Mueve las marcas de tiempo (bitácora, autorizaciones, kardex) a las fechas de los documentos."""
        db = self.db
        db.expire_all()
        fechas = {
            "REQ": {r.intCOMMastRequisicionKey: r.dteFecha for r in db.scalars(select(m.COMMastRequisicion))},
            "OC": {o.intCOMMastOrdenCompraKey: o.dteFecha for o in db.scalars(select(m.COMMastOrdenCompra))},
            "ENT": {e.intCOMMastEntradaKey: e.dteFecha for e in db.scalars(select(m.COMMastEntrada))},
        }
        fecha_folio = {e.vchFolio: e.dteFecha for e in db.scalars(select(m.COMMastEntrada))}
        ultima_entrada: dict[int, date] = {}
        contador: dict[tuple, int] = defaultdict(int)
        for b in db.scalars(select(m.GENBitacora).order_by(m.GENBitacora.bigGENBitacoraKey)):
            base = fechas.get(b.vchDocumento, {}).get(b.intDocumentoLink)
            if base is None:
                continue
            if b.vchDocumento == "OC" and b.vchAccion in ("ENTRADA", "RECEPCION"):
                if b.vchAccion == "ENTRADA":
                    ultima_entrada[b.intDocumentoLink] = fecha_folio.get((b.vchComentario or "").replace("Entrada ", ""), base)
                dia = ultima_entrada.get(b.intDocumentoLink, base)
                b.dtmFecha = datetime.combine(dia, datetime.min.time()) + timedelta(hours=12, minutes=5 if b.vchAccion == "ENTRADA" else 6)
                continue
            i = contador[(b.vchDocumento, b.intDocumentoLink)]
            contador[(b.vchDocumento, b.intDocumentoLink)] += 1
            b.dtmFecha = datetime.combine(base, datetime.min.time()) + timedelta(hours=9 + 2 * i, minutes=10 * i)
        for r in db.scalars(select(m.COMMastRequisicion).where(m.COMMastRequisicion.dtmFechaAutoriza.is_not(None))):
            r.dtmFechaAutoriza = datetime.combine(r.dteFecha, datetime.min.time()) + timedelta(days=1, hours=10, minutes=20)
        for a in db.scalars(select(m.COMDetOrdenCompraAutorizacion).where(m.COMDetOrdenCompraAutorizacion.dtmFechaAutoriza.is_not(None))):
            a.dtmFechaAutoriza = datetime.combine(fechas["OC"][a.intCOMMastOrdenCompraLink], datetime.min.time()) + timedelta(hours=11 + 3 * a.intOrden)
        detalle_entrada = {d.intCOMDetEntradaKey: d.intCOMMastEntradaLink for d in db.scalars(select(m.COMDetEntrada))}
        for c in db.scalars(select(m.INVCapaInventario)):
            if c.intCOMDetEntradaLink:
                c.dtmFecha = datetime.combine(fechas["ENT"][detalle_entrada[c.intCOMDetEntradaLink]], datetime.min.time()) + timedelta(hours=12)
        for mv in db.scalars(select(m.INVMovimiento)):
            if mv.vchDocumento == "ENT":
                mv.dtmFecha = datetime.combine(fechas["ENT"][mv.intDocumentoLink], datetime.min.time()) + timedelta(hours=12)
        for x in db.scalars(select(m.INVExistencia)):
            x.dtmUltimoMovimiento = db.scalar(select(func.max(m.INVMovimiento.dtmFecha)).where(
                m.INVMovimiento.intINVAlmacenLink == x.intINVAlmacenLink, m.INVMovimiento.intINVMaterialLink == x.intINVMaterialLink))
        db.commit()


def cargar_demo(db: Session) -> bool:
    if db.scalar(select(func.count()).select_from(m.COMMastRequisicion)):
        return False
    Demo(db).cargar()
    return True

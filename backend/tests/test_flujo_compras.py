from decimal import Decimal

import pytest


def opcion(client, h, catalogo, texto):
    ops = client.get(f"/api/catalogos/{catalogo}/opciones", headers=h).json()
    for o in ops:
        if texto in o["label"]:
            return o["value"]
    raise AssertionError(f"No existe {texto} en {catalogo}")


@pytest.fixture(scope="module")
def ids(client, login):
    h = login("admin")
    return {
        "MAT": opcion(client, h, "COM_TIPO_COMPRA", "Materiales"),
        "SER": opcion(client, h, "COM_TIPO_COMPRA", "Servicios"),
        "NORMAL": opcion(client, h, "COM_PRIORIDAD", "Normal"),
        "CC_CUL01": opcion(client, h, "PTO_CENTRO_COSTO", "CC-CUL01"),
        "CC_TRA": opcion(client, h, "PTO_CENTRO_COSTO", "CC-TRA"),
        "PLT01": opcion(client, h, "GEN_UBICACION", "PLT-01"),
        "MXN": opcion(client, h, "GEN_MONEDA", "MXN"),
        "USD": opcion(client, h, "GEN_MONEDA", "USD"),
        "UREA": opcion(client, h, "INV_MATERIAL", "FER-001"),
        "KCL": opcion(client, h, "INV_MATERIAL", "FER-002"),
        "FLETE": opcion(client, h, "COM_SERVICIO", "SER-003"),
        "C5101": opcion(client, h, "PTO_CUENTA_CONTABLE", "5101 "),
        "C5202": opcion(client, h, "PTO_CUENTA_CONTABLE", "5202 "),
        "C5100": opcion(client, h, "PTO_CUENTA_CONTABLE", "5100 "),
        "PRV1": opcion(client, h, "COM_PROVEEDOR", "PRV-001"),
        "PRV2": opcion(client, h, "COM_PROVEEDOR", "PRV-002"),
        "PRV5": opcion(client, h, "COM_PROVEEDOR", "PRV-005"),
        "C30": opcion(client, h, "GEN_CONDICION_PAGO", "30 días"),
        "ALM": opcion(client, h, "INV_ALMACEN", "ALM-PLT"),
    }


def agregar_cotizaciones(client, h, req_id, proveedores, moneda, archivo=True):
    for i, prv in enumerate(proveedores):
        files = {"archivo": ("cotización.pdf", b"%PDF-1.4 prueba", "application/pdf")} if archivo and i == 0 else None
        r = client.post(f"/api/requisiciones/{req_id}/cotizaciones", headers=h, files=files, data={
            "intCOMMastProveedorLink": prv, "dteFecha": "2026-12-01", "intGENMonedaLink": moneda,
            "decImporte": str(100000 + i * 5000), "intDiasEntrega": "5"})
        assert r.status_code == 200, r.text


def detalle(client, h, tipo, id_):
    r = client.get(f"/api/{tipo}/{id_}", headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def test_permisos_y_catalogos(client, login):
    assert client.get("/api/catalogos/GEN_MONEDA", headers=login("ftorres")).status_code == 403
    h = login("admin")
    r = client.post("/api/catalogos/GEN_MONEDA", headers=h, json={"vchClave": "EUR", "vchNombre": "Euro", "vchSimbolo": "€"})
    assert r.status_code == 200, r.text
    eur = r.json()["intGENMonedaKey"]
    r = client.post("/api/catalogos/GEN_MONEDA", headers=h, json={"vchClave": "EUR", "vchNombre": "Euro 2", "vchSimbolo": "€"})
    assert r.status_code == 400 and "duplicada" in r.json()["detail"]
    assert client.delete(f"/api/catalogos/GEN_MONEDA/{eur}", headers=h).status_code == 200
    assert all(o["value"] != eur for o in client.get("/api/catalogos/GEN_MONEDA/opciones", headers=h).json())
    filas = client.get("/api/catalogos/PTO_CENTRO_COSTO", headers=h).json()
    assert filas[0]["intSEGUsuarioResponsableLink__label"]
    me = client.get("/api/auth/me", headers=login("jperez")).json()
    assert me["permisos"]["COM_REQUISICION"] and any(mod["clave"] == "COM" for mod in me["menu"])


def test_flujo_materiales(client, login, ids):
    hs, hr, hc = login("jperez"), login("mlopez"), login("cramirez")
    req_in = {
        "intCOMTipoCompraLink": ids["MAT"], "intCOMPrioridadLink": ids["NORMAL"], "intPTOCentroCostoLink": ids["CC_CUL01"],
        "intGENUbicacionLink": ids["PLT01"], "intGENMonedaLink": ids["MXN"], "vchJustificacion": "Fertilización ciclo 2027",
        "partidas": [
            {"intINVMaterialLink": ids["UREA"], "intPTOCuentaContableLink": ids["C5101"], "decCantidad": 100, "decPrecioEstimado": 650},
            {"intINVMaterialLink": ids["KCL"], "intPTOCuentaContableLink": ids["C5101"], "decCantidad": 50, "decPrecioEstimado": 800},
        ],
    }
    # cuenta no afectable
    malo = {**req_in, "partidas": [{**req_in["partidas"][0], "intPTOCuentaContableLink": ids["C5100"]}]}
    assert client.post("/api/requisiciones", headers=hs, json=malo).status_code == 400
    # centro de costos no asignado
    assert client.post("/api/requisiciones", headers=login("rgarcia"), json=req_in).status_code == 400

    r = client.post("/api/requisiciones", headers=hs, json=req_in)
    assert r.status_code == 200, r.text
    req_id = r.json()["id"]
    assert r.json()["folio"] == "REQ-000001"
    d = detalle(client, hs, "requisiciones", req_id)
    assert d["estatus"]["clave"] == "PENDIENTE" and Decimal(str(d["decTotal"])) == Decimal("105000")

    # sin cotizaciones no se autoriza
    r = client.post(f"/api/requisiciones/{req_id}/autorizar", headers=hr, json={})
    assert r.status_code == 400 and "cotizaciones" in r.json()["detail"]
    agregar_cotizaciones(client, hs, req_id, [ids["PRV1"], ids["PRV2"], ids["PRV1"]], ids["MXN"])
    d = detalle(client, hs, "requisiciones", req_id)
    assert len(d["cotizaciones"]) == 3
    cot = d["cotizaciones"][0]
    archivo = client.get(f"/api/requisiciones/{req_id}/cotizaciones/{cot['intCOMDetRequisicionCotizacionKey']}/archivo", headers=hs)
    assert archivo.status_code == 200 and archivo.content.startswith(b"%PDF")

    # el solicitante no tiene permiso de autorizar; el responsable de otro CC no puede
    assert client.post(f"/api/requisiciones/{req_id}/autorizar", headers=hs, json={}).status_code == 403
    assert client.post(f"/api/requisiciones/{req_id}/autorizar", headers=login("rgarcia"), json={}).status_code == 400
    assert client.post(f"/api/requisiciones/{req_id}/autorizar", headers=hr, json={"motivo": "Ok"}).status_code == 200
    d = detalle(client, hs, "requisiciones", req_id)
    assert d["estatus"]["clave"] == "AUTORIZADA"
    p_urea, p_kcl = [p["intCOMDetRequisicionKey"] for p in d["partidas"]]

    pend = client.get("/api/requisiciones/partidas-pendientes", headers=hc).json()
    assert {p["intCOMDetRequisicionKey"] for p in pend} >= {p_urea, p_kcl}

    oc_base = {"intCOMMastProveedorLink": ids["PRV1"], "intGENMonedaLink": ids["MXN"], "intGENCondicionPagoLink": ids["C30"],
               "intGENUbicacionLink": ids["PLT01"], "intCOMDetRequisicionCotizacionLink": cot["intCOMDetRequisicionCotizacionKey"]}
    # excede lo pendiente
    r = client.post("/api/ordenes-compra", headers=hc, json={**oc_base, "partidas": [
        {"intCOMDetRequisicionLink": p_urea, "decCantidad": 101, "decPrecioUnitario": 640}]})
    assert r.status_code == 400

    # OC 1: 100 urea @640 + 30 KCl @790 -> subtotal 87,700 + IVA 16% = 101,732 > 100k -> jefe compras + dirección
    r = client.post("/api/ordenes-compra", headers=hc, json={**oc_base, "partidas": [
        {"intCOMDetRequisicionLink": p_urea, "decCantidad": 100, "decPrecioUnitario": 640},
        {"intCOMDetRequisicionLink": p_kcl, "decCantidad": 30, "decPrecioUnitario": 790}]})
    assert r.status_code == 200, r.text
    oc1 = r.json()["id"]
    d = detalle(client, hc, "ordenes-compra", oc1)
    assert Decimal(str(d["decTotal"])) == Decimal("101732") and d["estatus"]["clave"] == "PENDIENTE"
    assert [a["nivel"] for a in d["autorizaciones"]] == ["Validación del jefe de compras", "Dirección general"]
    assert detalle(client, hs, "requisiciones", req_id)["estatus"]["clave"] == "PARCIAL"

    # OC 2: 20 KCl @790 -> 18,328 -> jefe compras + responsable CC
    r = client.post("/api/ordenes-compra", headers=hc, json={**oc_base, "intCOMMastProveedorLink": ids["PRV2"], "partidas": [
        {"intCOMDetRequisicionLink": p_kcl, "decCantidad": 20, "decPrecioUnitario": 790}]})
    assert r.status_code == 200, r.text
    oc2 = r.json()["id"]
    d2 = detalle(client, hc, "ordenes-compra", oc2)
    assert [a["nivel"] for a in d2["autorizaciones"]] == ["Validación del jefe de compras", "Responsable del centro de costos"]
    assert detalle(client, hs, "requisiciones", req_id)["estatus"]["clave"] == "COMPLETA"

    hj, hd = login("lhernandez"), login("amartinez")
    # dirección no puede antes que el jefe de compras
    assert client.post(f"/api/ordenes-compra/{oc1}/autorizar", headers=hd, json={}).status_code == 400
    assert client.post(f"/api/ordenes-compra/{oc1}/autorizar", headers=hj, json={}).json()["estatus"] == "PENDIENTE"
    assert client.post(f"/api/ordenes-compra/{oc1}/autorizar", headers=hd, json={}).json()["estatus"] == "AUTORIZADA"
    # OC2: jefe valida, el responsable del CC rechaza -> requisición vuelve a Parcial
    client.post(f"/api/ordenes-compra/{oc2}/autorizar", headers=hj, json={})
    assert client.post(f"/api/ordenes-compra/{oc2}/rechazar", headers=hr, json={}).status_code == 400  # sin motivo
    assert client.post(f"/api/ordenes-compra/{oc2}/rechazar", headers=hr, json={"motivo": "Precio alto"}).status_code == 200
    assert detalle(client, hc, "ordenes-compra", oc2)["estatus"]["clave"] == "RECHAZADA"
    assert detalle(client, hs, "requisiciones", req_id)["estatus"]["clave"] == "PARCIAL"

    # Entradas parciales de almacén
    ha = login("ftorres")
    det = detalle(client, ha, "ordenes-compra", oc1)["partidas"]
    r = client.post("/api/entradas", headers=ha, json={"intCOMMastOrdenCompraLink": oc1, "intINVAlmacenLink": ids["ALM"], "vchFactura": "F-1",
                                                       "partidas": [{"intCOMDetOrdenCompraLink": det[0]["intCOMDetOrdenCompraKey"], "decCantidad": 60}]})
    assert r.status_code == 200, r.text
    assert r.json()["estatusOC"] == "PARCIAL"
    r = client.post("/api/entradas", headers=ha, json={"intCOMMastOrdenCompraLink": oc1, "intINVAlmacenLink": ids["ALM"],
                                                       "partidas": [{"intCOMDetOrdenCompraLink": det[0]["intCOMDetOrdenCompraKey"], "decCantidad": 41}]})
    assert r.status_code == 400  # excede pendiente
    r = client.post("/api/entradas", headers=ha, json={"intCOMMastOrdenCompraLink": oc1, "intINVAlmacenLink": ids["ALM"], "partidas": [
        {"intCOMDetOrdenCompraLink": det[0]["intCOMDetOrdenCompraKey"], "decCantidad": 40},
        {"intCOMDetOrdenCompraLink": det[1]["intCOMDetOrdenCompraKey"], "decCantidad": 30}]})
    assert r.status_code == 200 and r.json()["estatusOC"] == "COMPLETA"
    ent2 = r.json()["id"]

    ex = client.get(f"/api/inventario/existencias?almacen={ids['ALM']}", headers=ha).json()
    urea = next(x for x in ex if x["clave"] == "FER-001")
    assert Decimal(str(urea["decCantidad"])) == 100 and Decimal(str(urea["decImporte"])) == 64000
    kardex = client.get(f"/api/inventario/kardex?material={ids['UREA']}", headers=ha).json()
    assert len(kardex) == 2

    # cancelar la segunda entrada regresa la OC a Parcial y la existencia
    assert client.post(f"/api/entradas/{ent2}/cancelar", headers=ha, json={"motivo": "Error de captura"}).status_code == 200
    assert detalle(client, ha, "ordenes-compra", oc1)["estatus"]["clave"] == "PARCIAL"
    ex = client.get(f"/api/inventario/existencias?almacen={ids['ALM']}", headers=ha).json()
    assert Decimal(str(next(x for x in ex if x["clave"] == "FER-001")["decCantidad"])) == 60

    # presupuesto: hay ejercido y comprometido en CC-CUL01 / 5101
    disp = client.get(f"/api/presupuesto/disponible?anio=2026&centro={ids['CC_CUL01']}&cuenta={ids['C5101']}", headers=login("admin")).json()
    assert Decimal(str(disp[0]["ejercido"])) == Decimal("38400.00")  # 60 * 640
    assert Decimal(str(disp[0]["comprometido"])) == Decimal("49300.00")  # 40*640 + 30*790
    assert Decimal(str(disp[0]["requisitado"])) == Decimal("16000.00")  # 20 KCl pendientes de OC * 800

    inicio = client.get("/api/inicio", headers=hj).json()
    assert "resumen" in inicio


def test_flujo_servicios_usd(client, login, ids):
    hs, hr, hc, hj = login("jperez"), login("rgarcia"), login("cramirez"), login("lhernandez")
    r = client.post("/api/requisiciones", headers=hs, json={
        "intCOMTipoCompraLink": ids["SER"], "intCOMPrioridadLink": ids["NORMAL"], "intPTOCentroCostoLink": ids["CC_TRA"],
        "intGENUbicacionLink": ids["PLT01"], "intGENMonedaLink": ids["USD"],
        "partidas": [{"intCOMServicioLink": ids["FLETE"], "intPTOCuentaContableLink": ids["C5202"], "decCantidad": 100, "decPrecioEstimado": 20}]})
    assert r.status_code == 200, r.text
    req_id = r.json()["id"]
    agregar_cotizaciones(client, hs, req_id, [ids["PRV5"]] * 3, ids["USD"], archivo=False)
    assert client.post(f"/api/requisiciones/{req_id}/autorizar", headers=hr, json={}).status_code == 200
    d = detalle(client, hs, "requisiciones", req_id)
    r = client.post("/api/ordenes-compra", headers=hc, json={
        "intCOMMastProveedorLink": ids["PRV5"], "intGENMonedaLink": ids["USD"], "intGENCondicionPagoLink": ids["C30"],
        "intGENUbicacionLink": ids["PLT01"], "intCOMDetRequisicionCotizacionLink": d["cotizaciones"][1]["intCOMDetRequisicionCotizacionKey"],
        "partidas": [{"intCOMDetRequisicionLink": d["partidas"][0]["intCOMDetRequisicionKey"], "decCantidad": 100,
                      "decPrecioUnitario": 20, "decTasaIVA": 16, "decTasaRetencionIVA": 4}]})
    assert r.status_code == 200, r.text
    oc = r.json()["id"]
    o = detalle(client, hc, "ordenes-compra", oc)
    assert Decimal(str(o["decTotal"])) == Decimal("2240")  # 2000 + 320 - 80
    assert Decimal(str(o["decTipoCambio"])) > 17
    assert len(o["autorizaciones"]) == 2  # ~41k MXN: jefe compras + responsable CC
    client.post(f"/api/ordenes-compra/{oc}/autorizar", headers=hj, json={})
    assert client.post(f"/api/ordenes-compra/{oc}/autorizar", headers=hr, json={}).json()["estatus"] == "AUTORIZADA"

    ha = login("ftorres")
    det = o["partidas"][0]["intCOMDetOrdenCompraKey"]
    r = client.post("/api/entradas", headers=ha, json={"intCOMMastOrdenCompraLink": oc, "partidas": [
        {"intCOMDetOrdenCompraLink": det, "decPorcentajeAvance": 40}]})
    assert r.status_code == 200 and r.json()["estatusOC"] == "PARCIAL"
    assert client.post("/api/entradas", headers=ha, json={"intCOMMastOrdenCompraLink": oc, "partidas": [
        {"intCOMDetOrdenCompraLink": det, "decPorcentajeAvance": 61}]}).status_code == 400
    r = client.post("/api/entradas", headers=ha, json={"intCOMMastOrdenCompraLink": oc, "partidas": [
        {"intCOMDetOrdenCompraLink": det, "decPorcentajeAvance": 60}]})
    assert r.status_code == 200 and r.json()["estatusOC"] == "COMPLETA"
    lista = client.get("/api/entradas?tipo=SER", headers=ha).json()
    assert lista[0]["vchFolio"].startswith("ES-")


def test_peps():
    from app import models as m
    from app.database import SessionLocal
    from app.services import inventario
    from sqlalchemy import select

    with SessionLocal() as db:
        alm = db.scalars(select(m.INVAlmacen).where(m.INVAlmacen.vchClave == "ALM-EXT")).one().intINVAlmacenKey
        mat = db.scalars(select(m.INVMaterial).where(m.INVMaterial.vchClave == "REF-002")).one().intINVMaterialKey
        for cant, costo in ((Decimal(5), Decimal(1000)), (Decimal(5), Decimal(1200))):
            inventario.registrar_entrada(db, almacen_id=alm, material_id=mat, cantidad=cant, costo_unitario=costo,
                                         det_entrada_id=None, documento="AJU", documento_id=0, folio="PRUEBA", tipo="AJU_ENT")
        costo = inventario.consumir_peps(db, almacen_id=alm, material_id=mat, cantidad=Decimal(7), documento="SAL",
                                         documento_id=0, folio="PRUEBA")
        assert costo == Decimal(5 * 1000 + 2 * 1200)
        ex = db.scalars(select(m.INVExistencia).where(m.INVExistencia.intINVAlmacenLink == alm, m.INVExistencia.intINVMaterialLink == mat)).one()
        assert ex.decCantidad == 3 and ex.decImporte == 3600
        db.rollback()

"""Inventario valuado con PEPS (primeras entradas, primeras salidas)."""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..errors import ErrorNegocio
from .comun import redondear


def _tipo_mov(db: Session, clave: str) -> int:
    t = db.scalars(select(m.INVTipoMovimiento).where(m.INVTipoMovimiento.vchClave == clave)).one_or_none()
    if t is None:
        raise ErrorNegocio(f"No existe el tipo de movimiento {clave}")
    return t.intINVTipoMovimientoKey


def _existencia(db: Session, almacen_id: int, material_id: int) -> m.INVExistencia:
    ex = db.scalars(
        select(m.INVExistencia)
        .where(m.INVExistencia.intINVAlmacenLink == almacen_id, m.INVExistencia.intINVMaterialLink == material_id)
        .with_for_update()
    ).one_or_none()
    if ex is None:
        ex = m.INVExistencia(intINVAlmacenLink=almacen_id, intINVMaterialLink=material_id,
                             decCantidad=Decimal(0), decImporte=Decimal(0))
        db.add(ex)
        db.flush()
    return ex


def registrar_entrada(db: Session, *, almacen_id: int, material_id: int, cantidad: Decimal, costo_unitario: Decimal,
                      det_entrada_id: int, documento: str, documento_id: int, folio: str,
                      tipo: str = "ENT_COMPRA") -> m.INVCapaInventario:
    """Crea una capa PEPS, el movimiento de kardex y actualiza la existencia."""
    ahora = datetime.now()
    capa = m.INVCapaInventario(
        intINVAlmacenLink=almacen_id, intINVMaterialLink=material_id, dtmFecha=ahora,
        decCantidadOriginal=cantidad, decCantidadDisponible=cantidad, decCostoUnitario=costo_unitario,
        intCOMDetEntradaLink=det_entrada_id,
    )
    db.add(capa)
    db.flush()
    ex = _existencia(db, almacen_id, material_id)
    importe = redondear(cantidad * costo_unitario)
    ex.decCantidad = Decimal(ex.decCantidad) + cantidad
    ex.decImporte = Decimal(ex.decImporte) + importe
    ex.dtmUltimoMovimiento = ahora
    db.add(m.INVMovimiento(
        intINVAlmacenLink=almacen_id, intINVMaterialLink=material_id, intINVTipoMovimientoLink=_tipo_mov(db, tipo),
        intINVCapaInventarioLink=capa.intINVCapaInventarioKey, dtmFecha=ahora, decCantidad=cantidad,
        decCostoUnitario=costo_unitario, decImporte=importe, decExistenciaResultante=ex.decCantidad,
        vchDocumento=documento, intDocumentoLink=documento_id, vchFolioDocumento=folio,
    ))
    return capa


def cancelar_capa(db: Session, det_entrada_id: int, documento: str, documento_id: int, folio: str):
    """Revierte la capa creada por una entrada; solo si no ha sido consumida."""
    capa = db.scalars(
        select(m.INVCapaInventario).where(m.INVCapaInventario.intCOMDetEntradaLink == det_entrada_id).with_for_update()
    ).one_or_none()
    if capa is None:
        return
    if Decimal(capa.decCantidadDisponible) != Decimal(capa.decCantidadOriginal):
        raise ErrorNegocio("No se puede cancelar: el material de esta entrada ya tuvo salidas de inventario")
    ahora = datetime.now()
    cantidad = Decimal(capa.decCantidadOriginal)
    importe = redondear(cantidad * Decimal(capa.decCostoUnitario))
    ex = _existencia(db, capa.intINVAlmacenLink, capa.intINVMaterialLink)
    ex.decCantidad = Decimal(ex.decCantidad) - cantidad
    ex.decImporte = Decimal(ex.decImporte) - importe
    ex.dtmUltimoMovimiento = ahora
    capa.decCantidadDisponible = Decimal(0)
    capa.bitActivo = False
    db.add(m.INVMovimiento(
        intINVAlmacenLink=capa.intINVAlmacenLink, intINVMaterialLink=capa.intINVMaterialLink,
        intINVTipoMovimientoLink=_tipo_mov(db, "CAN_ENT_COMPRA"), intINVCapaInventarioLink=capa.intINVCapaInventarioKey,
        dtmFecha=ahora, decCantidad=-cantidad, decCostoUnitario=capa.decCostoUnitario, decImporte=-importe,
        decExistenciaResultante=ex.decCantidad, vchDocumento=documento, intDocumentoLink=documento_id,
        vchFolioDocumento=folio,
    ))


def consumir_peps(db: Session, *, almacen_id: int, material_id: int, cantidad: Decimal, documento: str,
                  documento_id: int, folio: str, tipo: str = "SAL_CONSUMO") -> Decimal:
    """Consume existencias tomando primero las capas más antiguas. Devuelve el costo total.

    Preparado para el futuro módulo de salidas de almacén.
    """
    ex = _existencia(db, almacen_id, material_id)
    if Decimal(ex.decCantidad) < cantidad:
        raise ErrorNegocio(f"Existencia insuficiente: disponible {ex.decCantidad}, solicitado {cantidad}")
    capas = db.scalars(
        select(m.INVCapaInventario)
        .where(
            m.INVCapaInventario.intINVAlmacenLink == almacen_id,
            m.INVCapaInventario.intINVMaterialLink == material_id,
            m.INVCapaInventario.decCantidadDisponible > 0,
        )
        .order_by(m.INVCapaInventario.dtmFecha, m.INVCapaInventario.intINVCapaInventarioKey)
        .with_for_update()
    ).all()
    restante, costo_total, ahora = cantidad, Decimal(0), datetime.now()
    tipo_id = _tipo_mov(db, tipo)
    for capa in capas:
        if restante <= 0:
            break
        toma = min(restante, Decimal(capa.decCantidadDisponible))
        capa.decCantidadDisponible = Decimal(capa.decCantidadDisponible) - toma
        importe = redondear(toma * Decimal(capa.decCostoUnitario))
        costo_total += importe
        restante -= toma
        ex.decCantidad = Decimal(ex.decCantidad) - toma
        ex.decImporte = Decimal(ex.decImporte) - importe
        db.add(m.INVMovimiento(
            intINVAlmacenLink=almacen_id, intINVMaterialLink=material_id, intINVTipoMovimientoLink=tipo_id,
            intINVCapaInventarioLink=capa.intINVCapaInventarioKey, dtmFecha=ahora, decCantidad=-toma,
            decCostoUnitario=capa.decCostoUnitario, decImporte=-importe, decExistenciaResultante=ex.decCantidad,
            vchDocumento=documento, intDocumentoLink=documento_id, vchFolioDocumento=folio,
        ))
    ex.dtmUltimoMovimiento = ahora
    return costo_total

"""Importación del tipo de cambio FIX desde el API SIE de Banxico (serie SF43718)."""
from datetime import date, datetime
from decimal import Decimal

import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..config import settings
from ..database import get_db
from ..deps import requiere
from ..errors import ErrorNegocio

router = APIRouter(prefix="/api/tipo-cambio", tags=["Tipo de cambio"])
SERIE_FIX = "SF43718"


class ImportarIn(BaseModel):
    desde: date
    hasta: date


@router.post("/banxico")
def importar_banxico(datos: ImportarIn, db: Session = Depends(get_db), _u=Depends(requiere("GEN_TIPO_CAMBIO", "ALTA"))):
    if not settings.BANXICO_TOKEN:
        raise ErrorNegocio("Configure la variable BANXICO_TOKEN con su token del SIE de Banxico")
    usd = db.scalars(select(m.GENMoneda).where(m.GENMoneda.vchClave == "USD")).one_or_none()
    if usd is None:
        raise ErrorNegocio("No existe la moneda USD")
    url = f"https://www.banxico.org.mx/SieAPIRest/service/v1/series/{SERIE_FIX}/datos/{datos.desde}/{datos.hasta}"
    try:
        r = httpx.get(url, headers={"Bmx-Token": settings.BANXICO_TOKEN}, timeout=30)
        r.raise_for_status()
        serie = r.json()["bmx"]["series"][0].get("datos", [])
    except Exception as e:  # noqa: BLE001
        raise ErrorNegocio(f"No se pudo consultar Banxico: {e}")
    nuevos = actualizados = 0
    for dato in serie:
        if dato["dato"] in ("N/E", ""):
            continue
        f = datetime.strptime(dato["fecha"], "%d/%m/%Y").date()
        valor = Decimal(dato["dato"].replace(",", ""))
        tc = db.scalars(select(m.GENTipoCambio).where(m.GENTipoCambio.intGENMonedaLink == usd.intGENMonedaKey,
                                                      m.GENTipoCambio.dteFecha == f)).one_or_none()
        if tc is None:
            db.add(m.GENTipoCambio(intGENMonedaLink=usd.intGENMonedaKey, dteFecha=f, decTipoCambio=valor, vchFuente="BANXICO FIX"))
            nuevos += 1
        else:
            tc.decTipoCambio, tc.vchFuente, tc.bitActivo = valor, "BANXICO FIX", True
            actualizados += 1
    db.commit()
    return {"nuevos": nuevos, "actualizados": actualizados}

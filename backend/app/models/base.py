"""Base declarativa y helpers de columnas.

Convención de nombres
---------------------
* Tablas: <MÓDULO>[Mast|Det]<Nombre>  -> COMMastOrdenCompra, COMDetOrdenCompra, GENMoneda
* Columnas con prefijo de tipo: int, big, vch, dec, dte (DATE), dtm (DATETIME2), bit, vbn (VARBINARY)
* Llave primaria:  int<Tabla>Key        -> intCOMMastOrdenCompraKey
* Llave foránea:   int<TablaDestino>[Rol]Link -> intCOMMastOrdenCompraLink, intSEGUsuarioResponsableLink
"""
from sqlalchemy import BigInteger, Boolean, Date, ForeignKey, Integer, LargeBinary, MetaData, Numeric, String, text
from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy.orm import DeclarativeBase, mapped_column

convencion = {
    "ix": "IX_%(table_name)s_%(column_0_N_name)s",
    "uq": "UQ_%(table_name)s_%(column_0_N_name)s",
    "ck": "CK_%(table_name)s_%(constraint_name)s",
    "fk": "FK_%(table_name)s_%(column_0_name)s",
    "pk": "PK_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=convencion)

    def to_dict(self, excluir: set[str] | None = None) -> dict:
        excluir = excluir or set()
        return {
            c.key: getattr(self, c.key)
            for c in self.__table__.columns
            if c.key not in excluir and not c.key.startswith("vbn")
        }


def pk(big: bool = False):
    return mapped_column(BigInteger if big else Integer, primary_key=True, autoincrement=True, sort_order=-100)


def big_pk():
    return mapped_column(BigInteger, primary_key=True, autoincrement=True, sort_order=-100)


def fk(destino: str, nullable: bool = False, index: bool = True):
    return mapped_column(Integer, ForeignKey(destino), nullable=nullable, index=index)


def vch(n: int, nullable: bool = True, **kw):
    return mapped_column(String(n), nullable=nullable, **kw)


def dec(p: int = 18, s: int = 2, nullable: bool = False, default=0):
    kw = {}
    if default is not None:
        kw = {"default": default, "server_default": text(str(default))}
    return mapped_column(Numeric(p, s), nullable=nullable, **kw)


def entero(nullable: bool = True, default=None):
    kw = {}
    if default is not None:
        kw = {"default": default, "server_default": text(str(default))}
    return mapped_column(Integer, nullable=nullable, **kw)


def bit(default: bool = False):
    return mapped_column(Boolean, nullable=False, default=default, server_default=text("1" if default else "0"))


def fecha(nullable: bool = True):
    return mapped_column(Date, nullable=nullable)


def fechahora(nullable: bool = True, **kw):
    return mapped_column(DATETIME2(0), nullable=nullable, **kw)


def binario():
    return mapped_column(LargeBinary, nullable=True)


class Auditoria:
    """Columnas de auditoría y baja lógica presentes en todas las tablas de negocio."""

    bitActivo = mapped_column(Boolean, nullable=False, default=True, server_default=text("1"), sort_order=900)
    intSEGUsuarioCreaLink = mapped_column(Integer, nullable=True, sort_order=901)
    dtmFechaCrea = mapped_column(DATETIME2(0), nullable=False, server_default=text("SYSDATETIME()"), sort_order=902)
    intSEGUsuarioModificaLink = mapped_column(Integer, nullable=True, sort_order=903)
    dtmFechaModifica = mapped_column(DATETIME2(0), nullable=True, sort_order=904)

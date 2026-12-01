"""Crea las tablas y carga los datos iniciales.

Uso:
    python -m app.seed            # crea tablas faltantes y carga datos si la BD está vacía
    python -m app.seed --reset    # BORRA todas las tablas y las vuelve a crear (solo desarrollo)
    python -m app.seed --ddl      # imprime el script DDL para SQL Server
    python -m app.seed --crear-bd # crea la base de datos si no existe (espera a SQL Server)
    python -m app.seed --demo     # además carga documentos de compras de demostración (si no hay requisiciones)
"""
import sys
import time

from sqlalchemy import create_engine, text
from sqlalchemy.dialects import mssql
from sqlalchemy.engine import make_url
from sqlalchemy.schema import CreateIndex, CreateTable

from ..config import settings
from ..database import SessionLocal, engine
from ..models import Base
from .cargar import cargar
from .demo import cargar_demo


def ddl() -> str:
    partes = ["-- Palmax ERP - Script de creación de tablas (SQL Server)",
              "-- Generado a partir de los modelos SQLAlchemy: python -m app.seed --ddl", ""]
    dialecto = mssql.dialect()
    for tabla in Base.metadata.sorted_tables:
        partes.append(str(CreateTable(tabla).compile(dialect=dialecto)).strip() + ";\nGO\n")
        for idx in sorted(tabla.indexes, key=lambda i: i.name):
            partes.append(str(CreateIndex(idx).compile(dialect=dialecto)).strip() + ";\nGO\n")
    return "\n".join(partes)


def crear_base_datos(intentos: int = 100):
    """Crea la base de datos si no existe (espera a que SQL Server acepte conexiones)."""
    url = make_url(settings.DATABASE_URL)
    maestro = create_engine(url.set(database="master"), isolation_level="AUTOCOMMIT")
    for i in range(intentos):
        try:
            with maestro.connect() as c:
                c.execute(text(f"IF DB_ID('{url.database}') IS NULL CREATE DATABASE [{url.database}]"))
            print(f"Base de datos {url.database} lista")
            return
        except Exception as e:  # noqa: BLE001
            print(f"Esperando a SQL Server ({i + 1}/{intentos}): {str(e)[:80]}")
            time.sleep(3)
        finally:
            maestro.dispose()
    raise SystemExit("No fue posible conectar a SQL Server")


def main():
    if "--ddl" in sys.argv:
        print(ddl())
        return
    if "--crear-bd" in sys.argv:
        crear_base_datos()
    if "--reset" in sys.argv:
        Base.metadata.drop_all(engine)
        print("Tablas eliminadas")
    Base.metadata.create_all(engine)
    print("Tablas creadas / verificadas")
    with SessionLocal() as db:
        if cargar(db):
            print("Datos iniciales cargados")
        else:
            print("La base de datos ya tenía datos; no se cargó nada")
    if "--demo" in sys.argv:
        with SessionLocal() as db:
            print("Documentos de demostración cargados" if cargar_demo(db) else "Ya existen documentos de compras; no se cargó la demostración")


if __name__ == "__main__":
    main()

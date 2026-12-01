"""Crea las tablas y carga los datos iniciales.

Uso:
    python -m app.seed            # crea tablas faltantes y carga datos si la BD está vacía
    python -m app.seed --reset    # BORRA todas las tablas y las vuelve a crear (solo desarrollo)
    python -m app.seed --ddl      # imprime el script DDL para SQL Server
"""
import sys

from sqlalchemy.dialects import mssql
from sqlalchemy.schema import CreateIndex, CreateTable

from ..database import SessionLocal, engine
from ..models import Base
from .cargar import cargar


def ddl() -> str:
    partes = ["-- Palmax ERP - Script de creación de tablas (SQL Server)",
              "-- Generado a partir de los modelos SQLAlchemy: python -m app.seed --ddl", ""]
    dialecto = mssql.dialect()
    for tabla in Base.metadata.sorted_tables:
        partes.append(str(CreateTable(tabla).compile(dialect=dialecto)).strip() + ";\nGO\n")
        for idx in sorted(tabla.indexes, key=lambda i: i.name):
            partes.append(str(CreateIndex(idx).compile(dialect=dialecto)).strip() + ";\nGO\n")
    return "\n".join(partes)


def main():
    if "--ddl" in sys.argv:
        print(ddl())
        return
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


if __name__ == "__main__":
    main()

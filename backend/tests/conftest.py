"""Pruebas de integración contra SQL Server (base de datos PalmaxTest).

Variable TEST_DATABASE_URL para apuntar a otra instancia. La base se crea y se recrea en cada corrida.
"""
import os

import pytest

URL = os.environ.get("TEST_DATABASE_URL", "mssql+pymssql://sa:Palmax#2026Dev@localhost:1433/PalmaxTest")
os.environ["DATABASE_URL"] = URL


def _crear_bd():
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url

    url = make_url(URL)
    maestro = create_engine(url.set(database="master"), isolation_level="AUTOCOMMIT")
    with maestro.connect() as c:
        c.execute(text(f"IF DB_ID('{url.database}') IS NULL CREATE DATABASE [{url.database}]"))
    maestro.dispose()


@pytest.fixture(scope="session", autouse=True)
def base_datos():
    _crear_bd()
    from app.database import SessionLocal, engine
    from app.models import Base
    from app.seed.cargar import cargar

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        cargar(db)
    yield


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient

    from app.main import app

    return TestClient(app)


@pytest.fixture(scope="session")
def login(client):
    tokens = {}

    def _login(usuario: str, contrasena: str = "Palmax2026!"):
        if usuario not in tokens:
            r = client.post("/api/auth/login", json={"usuario": usuario, "contrasena": contrasena})
            assert r.status_code == 200, r.text
            tokens[usuario] = {"Authorization": f"Bearer {r.json()['token']}"}
        return tokens[usuario]

    return _login

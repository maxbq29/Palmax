from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from .config import settings


def hash_contrasena(contrasena: str) -> str:
    return bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verificar_contrasena(contrasena: str, hash_: str) -> bool:
    try:
        return bcrypt.checkpw(contrasena.encode("utf-8"), hash_.encode("utf-8"))
    except ValueError:
        return False


def crear_token(usuario_id: int) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRA_MINUTOS)
    return jwt.encode({"sub": str(usuario_id), "exp": exp}, settings.JWT_SECRET, algorithm="HS256")


def leer_token(token: str) -> int | None:
    try:
        datos = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        return int(datos["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None

from datetime import datetime

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from .config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

@event.listens_for(Session, "before_flush")
def _auditoria(session, flush_context, instances):
    # El usuario de la petición se guarda en session.info["usuario_id"] (ver deps.usuario_sesion)
    uid = session.info.get("usuario_id")
    ahora = datetime.now()
    for obj in session.new:
        if hasattr(obj, "intSEGUsuarioCreaLink") and obj.intSEGUsuarioCreaLink is None:
            obj.intSEGUsuarioCreaLink = uid
        if hasattr(obj, "dtmFechaCrea") and obj.dtmFechaCrea is None:
            obj.dtmFechaCrea = ahora
    for obj in session.dirty:
        if hasattr(obj, "dtmFechaModifica") and session.is_modified(obj, include_collections=False):
            obj.intSEGUsuarioModificaLink = uid
            obj.dtmFechaModifica = ahora


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

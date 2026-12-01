from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .catalogos import ETIQUETAS, etiqueta_auto

from .config import settings
from .routers import auth, catalogos, entradas, inicio, inventario, ordenes_compra, presupuesto, proveedores, requisiciones, seguridad, tipo_cambio

app = FastAPI(title="Palmax ERP API", version="1.0.0",
              description="Backoffice para empresa de aceite de palma: compras, presupuesto, inventarios y catálogos.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)

@app.exception_handler(RequestValidationError)
async def error_validacion(_request: Request, exc: RequestValidationError):
    """Traduce los errores de validación a mensajes legibles en español."""
    mensajes = []
    for e in exc.errors():
        loc = [x for x in e.get("loc", []) if x not in ("body", "query", "path")]
        campo = next((x for x in reversed(loc) if isinstance(x, str)), "")
        nombre = ETIQUETAS.get(campo) or (etiqueta_auto(campo) if campo else "Dato")
        partida = next((x for x in loc if isinstance(x, int)), None)
        prefijo = f"Partida {partida + 1}: " if partida is not None else ""
        falta = e.get("type") == "missing" or e.get("input") in (None, "")
        mensajes.append(f"{prefijo}{'Falta' if falta else 'Valor no válido en'} '{nombre}'")
    return JSONResponse(status_code=422, content={"detail": " | ".join(dict.fromkeys(mensajes))})


for r in (auth, inicio, catalogos, seguridad, proveedores, presupuesto, requisiciones, ordenes_compra, entradas, inventario, tipo_cambio):
    app.include_router(r.router)


@app.get("/api/salud", tags=["Sistema"])
def salud():
    return {"ok": True}

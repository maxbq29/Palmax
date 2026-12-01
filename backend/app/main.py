from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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

for r in (auth, inicio, catalogos, seguridad, proveedores, presupuesto, requisiciones, ordenes_compra, entradas, inventario, tipo_cambio):
    app.include_router(r.router)


@app.get("/api/salud", tags=["Sistema"])
def salud():
    return {"ok": True}

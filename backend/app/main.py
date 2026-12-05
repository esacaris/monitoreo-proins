"""
Aplicación principal FastAPI
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.session import engine
from app.db.base import Base
from app.api.endpoints import auth, proyectos, hitos, actividades, gastos, inventarios, informes, compras, documentos, importacion

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Los archivos subidos NO se publican como estáticos: se descargan por la API con control de acceso.
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


@app.get("/")
async def root():
    return {
        "message": "Sistema de Gestión de Proyectos de Investigación - UNJBG",
        "version": settings.VERSION,
        "docs": f"{settings.API_V1_STR}/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["Autenticación"])
app.include_router(proyectos.router, prefix=f"{settings.API_V1_STR}/proyectos", tags=["Proyectos"])
app.include_router(hitos.router, prefix=f"{settings.API_V1_STR}/hitos", tags=["Hitos"])
app.include_router(actividades.router, prefix=f"{settings.API_V1_STR}/actividades", tags=["Actividades"])
app.include_router(gastos.router, prefix=f"{settings.API_V1_STR}/gastos", tags=["Gastos y Financiero"])
app.include_router(inventarios.router, prefix=f"{settings.API_V1_STR}/inventarios", tags=["Inventarios"])
app.include_router(informes.router, prefix=f"{settings.API_V1_STR}/informes", tags=["Informes"])
app.include_router(compras.router, prefix=f"{settings.API_V1_STR}/compras", tags=["Compras y Servicios"])
app.include_router(documentos.router, prefix=f"{settings.API_V1_STR}/documentos", tags=["Documentos"])
app.include_router(importacion.router, prefix=f"{settings.API_V1_STR}/importacion", tags=["Importación Excel"])

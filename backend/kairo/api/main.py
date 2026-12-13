"""Aplicación FastAPI: API por rol + fuentes simuladas + frontend compilado, en un solo puerto.

Endpoints delgados: validan la entrada, llaman al servicio y devuelven su resultado.
"""

from __future__ import annotations

import sys
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from kairo import __version__, config
from kairo.api import dependencias as dep
from kairo.services import servicios as s

DESCRIPCION = """
**Kairo: el momento justo para tu futuro profesional.**

API por rol para la demo del reto de la Unidad de Estrategia del Dato y Analítica
(Universidad Católica Luis Amigó). **Todos los datos son simulados.** No hay autenticación
real: el rol se elige en la interfaz (B11).
"""

TAGS = [
    {"name": "Estudiante", "description": "¿Qué tan cerca estoy de mi perfil y qué hago ahora?"},
    {"name": "Director", "description": "Cobertura del pensum, brechas, intereses, disponibilidad y demanda."},
    {"name": "Empresas", "description": "Talento por competencias (solo con consentimiento, sin notas)."},
    {"name": "Academias", "description": "Catálogo y demanda proyectada."},
    {"name": "Expertos", "description": "Charlas, mentorías y retos, y el interés que generan."},
    {"name": "Admin", "description": "Calidad de datos, linaje y estado de las fuentes."},
]

api = APIRouter(prefix="/api")


@api.get("/salud", tags=["Admin"], summary="Estado del servicio")
def salud() -> dict:
    return {"estado": "ok", "version": __version__, "datos": "simulados"}


@api.get("/estudiantes", tags=["Estudiante"], summary="Lista de estudiantes (seudonimizados)")
def listar_estudiantes(svc: Annotated[s.ServicioEstudiante, Depends(dep.servicio_estudiante)]) -> list[dict]:
    return svc.listar()


@api.get("/estudiantes/{id_estudiante}/ruta", tags=["Estudiante"], summary="Ruta completa: progreso, competencias, afinidad, brecha y recomendaciones")
def ruta_estudiante(
    id_estudiante: str,
    svc: Annotated[s.ServicioEstudiante, Depends(dep.servicio_estudiante)],
    horas: Annotated[float | None, Query(ge=0, le=60, description="Simular otras horas semanales disponibles")] = None,
) -> dict:
    try:
        return svc.ruta(id_estudiante, horas)
    except s.NoEncontrado as err:
        raise HTTPException(404, str(err)) from err


@api.get("/director/resumen", tags=["Director"], summary="Tablero del programa")
def director(svc: Annotated[s.ServicioDirector, Depends(dep.servicio_director)]) -> dict:
    return svc.resumen()


@api.get("/empresas/resumen", tags=["Empresas"], summary="Talento por competencias y ofertas")
def empresas(svc: Annotated[s.ServicioEmpresas, Depends(dep.servicio_empresas)]) -> dict:
    return svc.resumen()


@api.get("/academias/resumen", tags=["Academias"], summary="Catálogo con demanda proyectada")
def academias(svc: Annotated[s.ServicioAcademias, Depends(dep.servicio_academias)]) -> dict:
    return svc.resumen()


@api.get("/expertos/resumen", tags=["Expertos"], summary="Eventos e interés proyectado")
def expertos(svc: Annotated[s.ServicioExpertos, Depends(dep.servicio_expertos)]) -> dict:
    return svc.resumen()


@api.get("/admin/resumen", tags=["Admin"], summary="Calidad de datos y linaje")
def admin(svc: Annotated[s.ServicioAdmin, Depends(dep.servicio_admin)]) -> dict:
    return svc.resumen()


def crear_app(con_mock: bool = True, con_frontend: bool = True) -> FastAPI:
    app = FastAPI(title="Kairo API", version=__version__, description=DESCRIPCION, openapi_tags=TAGS)
    app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["GET"], allow_headers=["*"])
    app.include_router(api)
    if con_mock:
        sys.path.insert(0, str(config.ROOT / "mock-apis"))
        from kairo_mock.app import create_mock_app

        app.mount("/mock", create_mock_app())
    if con_frontend and (config.FRONTEND_DIST / "index.html").exists():
        app.mount("/assets", StaticFiles(directory=config.FRONTEND_DIST / "assets"), name="assets")

        @app.get("/{ruta:path}", include_in_schema=False)
        def spa(ruta: str):
            # index.html y el snapshot cambian en cada build: el navegador debe revalidarlos.
            # Los archivos de /assets llevan un hash en el nombre, así que sí se pueden guardar en caché.
            sin_cache = {"Cache-Control": "no-cache"}
            archivo = config.FRONTEND_DIST / ruta
            if ruta and archivo.is_file() and config.FRONTEND_DIST.resolve() in archivo.resolve().parents:
                return FileResponse(archivo, headers=sin_cache)
            return FileResponse(config.FRONTEND_DIST / "index.html", headers=sin_cache)

    return app


app = crear_app()

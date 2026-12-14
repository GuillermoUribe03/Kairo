"""Servicios simulados que imitan los sistemas de la universidad y del entorno.

Cada fuente es una sub-aplicación FastAPI con su propio formato de respuesta,
tal como ocurriría con sistemas reales de distintos proveedores:

- ``/mock/api-academica``        sistema académico (listas planas, historial paginado por página)
- ``/mock/api-encuestas``        encuesta de intereses y disponibilidad
- ``/mock/api-oferta-formativa`` catálogo de academias y aliados
- ``/mock/api-eventos``          charlas, mentorías y retos de expertos
- ``/mock/api-mercado-laboral``  ofertas de empleo (paginación estilo ``next``)
- ``/mock/taxonomia-competencias`` taxonomía de referencia

Todos los datos son SIMULADOS (``scripts/generate_data.py``).
"""

from __future__ import annotations

import json
from functools import cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query

SOURCES_DIR = Path(__file__).resolve().parents[2] / "data" / "sources"


@cache
def _load(nombre: str) -> dict:
    ruta = SOURCES_DIR / f"{nombre}.json"
    if not ruta.exists():
        raise HTTPException(503, f"Fuente {nombre} no generada. Ejecuta: python scripts/generate_data.py")
    return json.loads(ruta.read_text(encoding="utf-8"))


def reset_cache() -> None:
    """Olvida los archivos cargados (útil tras regenerar los datos)."""
    _load.cache_clear()


def _academica() -> FastAPI:
    app = FastAPI(title="api-academica (simulada)", description="Sistema académico institucional. Datos anonimizados y SIMULADOS.")

    @app.get("/programas")
    def programas() -> list[dict]:
        return _load("api-academica")["programas"]

    @app.get("/asignaturas")
    def asignaturas() -> list[dict]:
        return _load("api-academica")["asignaturas"]

    @app.get("/estudiantes")
    def estudiantes() -> list[dict]:
        return _load("api-academica")["estudiantes"]

    @app.get("/historial")
    def historial(pagina: int = Query(1, ge=1), por_pagina: int = Query(1000, ge=1, le=5000)) -> dict:
        datos = _load("api-academica")["historial"]
        inicio = (pagina - 1) * por_pagina
        return {"pagina": pagina, "total_paginas": -(-len(datos) // por_pagina), "registros": datos[inicio : inicio + por_pagina]}

    @app.get("/extension")
    def extension() -> list[dict]:
        return _load("api-academica")["extension"]

    return app


def _encuestas() -> FastAPI:
    app = FastAPI(title="api-encuestas (simulada)", description="Encuesta de intereses y disponibilidad. SIMULADA.")

    @app.get("/respuestas")
    def respuestas() -> dict:
        datos = _load("api-encuestas")
        return {"encuesta": datos["encuesta"], "total": len(datos["respuestas"]), "items": datos["respuestas"]}

    return app


def _oferta() -> FastAPI:
    app = FastAPI(title="api-oferta-formativa (simulada)", description="Catálogo de academias y aliados. Duraciones APROXIMADAS.")

    @app.get("/catalogo")
    def catalogo() -> dict:
        return _load("api-oferta-formativa")

    return app


def _eventos() -> FastAPI:
    app = FastAPI(title="api-eventos (simulada)", description="Charlas, mentorías y retos de expertos. SIMULADOS.")

    @app.get("/eventos")
    def eventos() -> list[dict]:
        return _load("api-eventos")["eventos"]

    return app


def _mercado() -> FastAPI:
    app = FastAPI(title="api-mercado-laboral (simulada)", description="Ofertas de empleo y prácticas. Empresas SIMULADAS.")

    @app.get("/ofertas")
    def ofertas(page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=200)) -> dict:
        datos = _load("api-mercado-laboral")["ofertas"]
        inicio = (page - 1) * size
        siguiente = page + 1 if inicio + size < len(datos) else None
        return {"count": len(datos), "next": siguiente, "results": datos[inicio : inicio + size]}

    return app


def _taxonomia() -> FastAPI:
    app = FastAPI(title="taxonomia-competencias", description="Referencia de competencias y perfiles, enlazados con ESCO v1.2.0.")

    @app.get("/competencias")
    def competencias() -> dict:
        datos = _load("taxonomia-competencias")
        return {"escala": datos["escala"], "esco": datos.get("esco"), "competencias": datos["competencias"]}

    @app.get("/perfiles")
    def perfiles() -> list[dict]:
        return _load("taxonomia-competencias")["perfiles"]

    return app


FUENTES = {
    "api-academica": _academica,
    "api-encuestas": _encuestas,
    "api-oferta-formativa": _oferta,
    "api-eventos": _eventos,
    "api-mercado-laboral": _mercado,
    "taxonomia-competencias": _taxonomia,
}


def create_mock_app() -> FastAPI:
    """Crea la aplicación que agrupa las fuentes simuladas bajo ``/<fuente>``."""
    app = FastAPI(title="Kairo: fuentes simuladas", description="Cada fuente tiene su propia documentación en /<fuente>/docs")
    for nombre, fabrica in FUENTES.items():
        app.mount(f"/{nombre}", fabrica())

    @app.get("/")
    def indice() -> dict:
        return {"fuentes": list(FUENTES), "aviso": "Todos los datos son simulados."}

    return app

"""Inyección de dependencias: los endpoints piden servicios con ``Depends`` y no saben
de dónde salen los datos. En las pruebas se reemplazan con ``app.dependency_overrides``."""

from __future__ import annotations

from functools import lru_cache

from kairo import config
from kairo.engine.motor import MotorKairo
from kairo.repositories.repositorio import RepositorioKairo, RepositorioSQLite
from kairo.services import servicios as s


@lru_cache(maxsize=1)
def obtener_repositorio() -> RepositorioKairo:
    return RepositorioSQLite(config.WAREHOUSE_PATH)


@lru_cache(maxsize=1)
def obtener_motor() -> MotorKairo:
    return MotorKairo(obtener_repositorio().catalogo())


def _crear(clase):
    @lru_cache(maxsize=1)
    def fabrica():
        return clase(obtener_repositorio(), obtener_motor())

    return fabrica


servicio_estudiante = _crear(s.ServicioEstudiante)
servicio_director = _crear(s.ServicioDirector)
servicio_empresas = _crear(s.ServicioEmpresas)
servicio_academias = _crear(s.ServicioAcademias)
servicio_expertos = _crear(s.ServicioExpertos)
servicio_admin = _crear(s.ServicioAdmin)

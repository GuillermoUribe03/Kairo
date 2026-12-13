"""Estrategias de recomendación por etapa (patrón Strategy).

Ambas comparten la fórmula
    puntaje = cierre_de_brecha × ajuste_etapa × ajuste_modalidad × ajuste_carga
y solo difieren en cómo miden el cierre de brecha, en los pesos por tipo
de actividad y en si fuerzan variedad. Agregar una etapa nueva (por ejemplo,
"egresado") es escribir otra estrategia, sin tocar el recomendador.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping

from kairo.domain import reglas
from kairo.domain.models import Actividad, Perfil
from kairo.engine.calculos import afinidad, sumar_aportes


class EstrategiaRecomendacion(ABC):
    etapa: str
    diversificar: bool = False
    cupos_expertos: int = 0
    """Cupos de la lista reservados para charlas y mentorías con expertos."""

    def admite(self, actividad: Actividad) -> bool:
        """Si la actividad es apropiada para la etapa."""
        return True

    def ajuste_etapa(self, actividad: Actividad) -> float:
        return reglas.AJUSTE_ETAPA[self.etapa].get(actividad.tipo, 1.0)

    @abstractmethod
    def cierre_de_brecha(self, niveles: Mapping[str, float], actividad: Actividad, perfiles: Mapping[str, Perfil], objetivo: str | None) -> tuple[float, str, float, float]:
        """Devuelve (cierre, perfil_mas_beneficiado, afinidad_antes, afinidad_despues)."""


class EstrategiaExploracion(EstrategiaRecomendacion):
    """Semestres 1 a 4: el cierre de brecha se promedia sobre TODOS los perfiles,
    pesan más charlas y cursos cortos, y la lista final se diversifica."""

    etapa = "exploracion"
    diversificar = True
    cupos_expertos = reglas.CUPOS_EXPERTOS_EXPLORACION

    def admite(self, actividad: Actividad) -> bool:
        return actividad.tipo in reglas.TIPOS_EXPLORACION or actividad.horas_totales <= reglas.MAX_HORAS_EXPLORACION

    def cierre_de_brecha(self, niveles, actividad, perfiles, objetivo):
        nuevos = sumar_aportes(niveles, actividad.aportes)
        deltas = {p.codigo: afinidad(nuevos, p.requeridos) - afinidad(niveles, p.requeridos) for p in perfiles.values()}
        mejor = max(deltas, key=lambda k: (deltas[k], k))
        promedio_antes = sum(afinidad(niveles, p.requeridos) for p in perfiles.values()) / len(perfiles)
        return sum(deltas.values()) / len(deltas), mejor, promedio_antes, promedio_antes + sum(deltas.values()) / len(deltas)


class EstrategiaConsolidacion(EstrategiaRecomendacion):
    """Semestre 5 en adelante: el cierre de brecha es cuánto sube la afinidad con el
    perfil objetivo; pesan más certificaciones, diplomados y retos."""

    etapa = "consolidacion"

    def cierre_de_brecha(self, niveles, actividad, perfiles, objetivo):
        perfil = perfiles[objetivo] if objetivo else next(iter(perfiles.values()))
        antes = afinidad(niveles, perfil.requeridos)
        despues = afinidad(sumar_aportes(niveles, actividad.aportes), perfil.requeridos)
        return despues - antes, perfil.codigo, antes, despues


def estrategia_para(etapa: str) -> EstrategiaRecomendacion:
    """Fábrica de estrategias según la etapa del estudiante."""
    return {"exploracion": EstrategiaExploracion, "consolidacion": EstrategiaConsolidacion}[etapa]()

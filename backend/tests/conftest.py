"""Fixtures compartidas: un catálogo mínimo hecho a mano, con resultados calculables a mano."""

from __future__ import annotations

from datetime import date

import pytest

from kairo.domain.models import Actividad, Asignatura, Competencia, Estudiante, OfertaLaboral, Perfil
from kairo.engine.motor import Catalogo


def actividad(id_: str, tipo: str, aportes: dict[str, float], horas_semana: float = 2, modalidad: str = "virtual", horario_fijo: bool = False,
              horas_totales: float = 20, fecha: str | None = None, costo: int = 0) -> Actividad:
    return Actividad(id=id_, nombre=f"Actividad {id_}", proveedor="Prueba", tipo=tipo, horas_totales=horas_totales, semanas=horas_totales / horas_semana,
                     horas_semana=horas_semana, modalidad=modalidad, horario_fijo=horario_fijo, costo_cop=costo, aportes=aportes, fecha=fecha)


def estudiante(semestre: int = 6, interes: str | None = "A", horas: float = 10, trabaja: bool = False, hogar: bool = False,
               aprobadas: tuple[str, ...] = ("S1", "S2"), hechas: tuple[str, ...] = (), anterior: str | None = None) -> Estudiante:
    return Estudiante(id="EST-T", semestre=semestre, interes=interes, interes_anterior=anterior, horas_disponibles=horas, horas_imputadas=False,
                      trabaja=trabaja, hogar=hogar, modalidad_preferida="virtual", consentimiento=True, asignaturas_aprobadas=aprobadas,
                      actividades_completadas=hechas)


@pytest.fixture
def catalogo() -> Catalogo:
    comps = {c: Competencia(c, f"Comp {c}") for c in ("X", "Y", "Z")}
    perfiles = {
        "A": Perfil("A", "Perfil A", {"X": 2.0, "Y": 2.0}),  # Σ requerido = 4
        "B": Perfil("B", "Perfil B", {"Z": 2.0}),
    }
    asignaturas = {
        "S1": Asignatura("S1", "Asig 1", 1, 3, {"X": 1.0}),
        "S2": Asignatura("S2", "Asig 2", 2, 3, {"X": 0.5, "Y": 0.5}),
        "S3": Asignatura("S3", "Asig 3", 3, 4, {"Z": 1.0}),
    }
    actividades = {
        "CERT-Y": actividad("CERT-Y", "certificacion", {"Y": 0.75}, horas_semana=5, horas_totales=60),
        "CURSO-X": actividad("CURSO-X", "curso", {"X": 0.5}, horas_semana=4, horas_totales=24),
        "CURSO-Z": actividad("CURSO-Z", "curso", {"Z": 0.5}, horas_semana=4, horas_totales=24),
        "CHARLA-Z": actividad("CHARLA-Z", "charla", {"Z": 0.25}, horas_semana=2, horas_totales=2, fecha="2027-01-10"),
        "CHARLA-PASADA": actividad("CHARLA-PASADA", "charla", {"Y": 0.25}, horas_semana=2, horas_totales=2, fecha="2026-01-10"),
        "DIPLO-Y": actividad("DIPLO-Y", "diplomado", {"Y": 1.0}, horas_semana=12, horas_totales=120, modalidad="presencial", horario_fijo=True),
    }
    ofertas = [OfertaLaboral("O1", "Analista", "E1", "junior", "Medellín", "A", {"X": 2.0, "Y": 2.0}),
               OfertaLaboral("O2", "Analista", "E2", "junior", "Medellín", "A", {"X": 2.0})]
    return Catalogo(comps, perfiles, asignaturas, actividades, ofertas, date(2026, 12, 13))

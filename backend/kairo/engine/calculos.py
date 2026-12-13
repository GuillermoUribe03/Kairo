"""Fórmulas base del motor (B7). Funciones puras, probadas con resultados conocidos.

    nivel(c)          = mín(3, Σ aportes de asignaturas aprobadas + actividades completadas)
    afinidad(perfil)  = Σ mín(nivel(c), requerido(c)) ÷ Σ requerido(c)
    requerido(c)      = redondeo a 0,5 de (3 × frecuencia de c en las ofertas del perfil)
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from kairo.domain import reglas
from kairo.domain.models import Actividad, Asignatura, Estudiante, OfertaLaboral, Vector


@dataclass(frozen=True)
class EvidenciaCompetencia:
    """De dónde viene cada punto de nivel (linaje del cálculo)."""

    competencia: str
    origen: str
    """asignatura | actividad"""
    id: str
    nombre: str
    aporte: float


def calcular_niveles(
    estudiante: Estudiante,
    asignaturas: Mapping[str, Asignatura],
    actividades: Mapping[str, Actividad],
) -> tuple[Vector, list[EvidenciaCompetencia]]:
    """Suma los aportes de lo aprobado y completado, con tope en 3."""
    suma: dict[str, float] = defaultdict(float)
    evidencias: list[EvidenciaCompetencia] = []
    for codigo in estudiante.asignaturas_aprobadas:
        asig = asignaturas.get(codigo)
        if asig is None:
            continue
        for comp, aporte in asig.aportes.items():
            suma[comp] += aporte
            evidencias.append(EvidenciaCompetencia(comp, "asignatura", asig.codigo, asig.nombre, aporte))
    for id_act in estudiante.actividades_completadas:
        act = actividades.get(id_act)
        if act is None:
            continue
        for comp, aporte in act.aportes.items():
            suma[comp] += aporte
            evidencias.append(EvidenciaCompetencia(comp, "actividad", act.id, act.nombre, aporte))
    niveles = {c: round(min(reglas.NIVEL_MAXIMO, v), 2) for c, v in suma.items()}
    return niveles, evidencias


def sumar_aportes(niveles: Mapping[str, float], aportes: Mapping[str, float]) -> Vector:
    """Niveles que tendría el estudiante tras completar una actividad."""
    nuevo = dict(niveles)
    for comp, aporte in aportes.items():
        nuevo[comp] = min(reglas.NIVEL_MAXIMO, nuevo.get(comp, 0.0) + aporte)
    return nuevo


def afinidad(niveles: Mapping[str, float], requeridos: Mapping[str, float]) -> float:
    """Fracción (0 a 1) del nivel requerido por el perfil que ya está cubierta."""
    total = sum(requeridos.values())
    if total <= 0:
        return 0.0
    cubierto = sum(min(niveles.get(c, 0.0), r) for c, r in requeridos.items())
    return cubierto / total


def brecha(niveles: Mapping[str, float], requeridos: Mapping[str, float]) -> Vector:
    """Lo que falta por competencia para cumplir el perfil (solo valores positivos)."""
    return {c: round(r - niveles.get(c, 0.0), 2) for c, r in requeridos.items() if r - niveles.get(c, 0.0) > 1e-9}


def redondear_medio(x: float) -> float:
    """Redondeo al 0,5 más cercano (0,75 → 1,0; 1,2 → 1,0)."""
    return int(x * 2 + 0.5) / 2


@dataclass(frozen=True)
class RequisitosPerfil:
    perfil: str
    n_ofertas: int
    frecuencias: Vector
    requeridos: Vector


def derivar_requisitos(ofertas: Iterable[OfertaLaboral], perfiles: Iterable[str]) -> dict[str, RequisitosPerfil]:
    """El nivel que exige cada perfil sale de la demanda real de ofertas, no se fija a mano.

    frecuencia(c) = ofertas del perfil que piden c ÷ ofertas del perfil
    requerido(c)  = redondeo a 0,5 de 3 × frecuencia(c), si frecuencia ≥ umbral
    """
    por_perfil: dict[str, list[OfertaLaboral]] = defaultdict(list)
    for o in ofertas:
        if o.perfil:
            por_perfil[o.perfil].append(o)
    resultado = {}
    for p in perfiles:
        lista = por_perfil.get(p, [])
        n = len(lista)
        conteo: dict[str, int] = defaultdict(int)
        for o in lista:
            for comp in o.requeridos:
                conteo[comp] += 1
        exacta = {c: k / n for c, k in conteo.items()} if n else {}
        # el nivel se calcula con la proporción exacta; el redondeo a 3 decimales es solo para mostrarla
        req = {c: redondear_medio(reglas.NIVEL_MAXIMO * f) for c, f in exacta.items() if f >= reglas.UMBRAL_FRECUENCIA}
        frec = {c: round(f, 3) for c, f in exacta.items()}
        req = {c: v for c, v in req.items() if v > 0}
        resultado[p] = RequisitosPerfil(p, n, frec, req)
    return resultado


def coincidencia_oferta(niveles: Mapping[str, float], oferta: OfertaLaboral) -> float:
    """Coincidencia estudiante-oferta: la misma fórmula de afinidad, con el vector de la oferta.
    Se prefiere a la similitud coseno porque no premia tener competencias que la oferta no pide
    y se explica igual que la afinidad (ver ADR-0005)."""
    return afinidad(niveles, oferta.requeridos)


def etapa_de(estudiante: Estudiante) -> str:
    return "exploracion" if estudiante.semestre <= reglas.ULTIMO_SEMESTRE_EXPLORACION else "consolidacion"

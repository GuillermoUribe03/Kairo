"""Entidades del dominio. Son dataclasses inmutables: el motor solo las lee."""

from __future__ import annotations

from dataclasses import dataclass, field

Vector = dict[str, float]
"""Niveles o aportes por código de competencia (escala 0 a 3)."""


@dataclass(frozen=True)
class Competencia:
    codigo: str
    nombre: str
    descripcion: str = ""


@dataclass(frozen=True)
class Perfil:
    codigo: str
    nombre: str
    requeridos: Vector
    """Nivel requerido por competencia, derivado de la demanda del mercado."""
    n_ofertas: int = 0


@dataclass(frozen=True)
class Asignatura:
    codigo: str
    nombre: str
    semestre: int
    creditos: int
    aportes: Vector


@dataclass(frozen=True)
class Actividad:
    id: str
    nombre: str
    proveedor: str
    tipo: str
    """charla | mentoria | curso | reto | certificacion | diplomado"""
    horas_totales: float
    semanas: float
    horas_semana: float
    modalidad: str
    """virtual | hibrida | presencial"""
    horario_fijo: bool
    costo_cop: int
    aportes: Vector
    origen: str = "oferta"
    """oferta (api-oferta-formativa) | evento (api-eventos)"""
    fecha: str | None = None
    cupos: int | None = None


@dataclass(frozen=True)
class Estudiante:
    id: str
    semestre: int
    interes: str | None
    interes_anterior: str | None
    horas_disponibles: float
    horas_imputadas: bool
    trabaja: bool
    hogar: bool
    modalidad_preferida: str | None
    consentimiento: bool
    asignaturas_aprobadas: tuple[str, ...] = ()
    asignaturas_en_curso: tuple[str, ...] = ()
    actividades_completadas: tuple[str, ...] = ()
    promedio: float | None = None
    tiene_encuesta: bool = True


@dataclass(frozen=True)
class OfertaLaboral:
    id: str
    cargo: str
    empresa: str
    nivel: str
    ciudad: str
    perfil: str | None
    requeridos: Vector
    habilidades_originales: tuple[str, ...] = field(default_factory=tuple)

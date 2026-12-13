"""Reglas de negocio explícitas del motor. Todo número que influye en una
recomendación vive aquí, con su justificación, para poder explicarlo al jurado.
Ver docs/07-logica-y-criterios.md.
"""

from __future__ import annotations

NIVEL_MAXIMO = 3.0

# Aporte de una actividad complementaria a cada competencia que declara, según su tipo.
# Criterio: profundidad y evaluación de la actividad (una charla sensibiliza, una
# certificación evalúa, un diplomado tiene más de 100 horas).
APORTE_POR_TIPO: dict[str, float] = {
    "charla": 0.25,
    "mentoria": 0.25,
    "curso": 0.5,
    "reto": 0.5,
    "certificacion": 0.75,
    "diplomado": 1.0,
}

# Requisito de un perfil: 3 x frecuencia de la competencia en sus ofertas, redondeado a 0,5.
# Si la frecuencia es menor que este umbral, la competencia no se exige al perfil.
UMBRAL_FRECUENCIA = 0.15

# Nivel exigido por una oferta laboral según su seniority (para la coincidencia con ofertas).
NIVEL_POR_SENIORITY: dict[str, float] = {"practicante": 1.5, "junior": 2.0, "semi-senior": 2.5}

# Etapas (B3): exploración hasta el semestre 4, consolidación desde el 5.
ULTIMO_SEMESTRE_EXPLORACION = 4
SEMESTRE_PERFIL_PROFESIONAL = 8

# En exploración solo se sugieren actividades cortas: charlas, mentorías, cursos
# y cualquier actividad de hasta este número de horas (B3: "charlas y cursos cortos").
TIPOS_EXPLORACION = {"charla", "mentoria", "curso"}
MAX_HORAS_EXPLORACION = 40.0

# Ajuste de etapa por tipo de actividad.
AJUSTE_ETAPA: dict[str, dict[str, float]] = {
    "exploracion": {"charla": 1.3, "mentoria": 1.2, "curso": 1.2, "reto": 0.9, "certificacion": 0.8, "diplomado": 0.6},
    "consolidacion": {"charla": 0.7, "mentoria": 0.9, "curso": 1.0, "reto": 1.3, "certificacion": 1.3, "diplomado": 1.2},
}

# Ajuste de modalidad para quien trabaja (o tiene responsabilidades de hogar).
AJUSTE_MODALIDAD_TRABAJA: dict[str, float] = {"virtual": 1.0, "hibrida": 0.8, "presencial": 0.6}
PENALIZACION_HORARIO_FIJO = 0.85
PENALIZACION_HOGAR_HORARIO_FIJO = 0.9

# Ajuste de carga: si la actividad pide más horas por semana de las disponibles,
# su puntaje se multiplica por disponibles/requeridas (con este piso) y se sugiere
# para el periodo intersemestral.
PISO_AJUSTE_CARGA = 0.3
HORAS_POR_DEFECTO = 6.0
"""Horas semanales supuestas cuando el estudiante no respondió (se marca como imputado)."""

# Diversidad en exploración: cada actividad adicional que favorece al mismo perfil
# multiplica su puntaje por este factor al construir la lista.
FACTOR_DIVERSIDAD = 0.75

# En exploración, la lista siempre reserva cupos para encuentros con expertos de la
# industria (B3): su aporte en competencias es pequeño, pero su valor es descubrir perfiles.
TIPOS_EXPERTOS = ("charla", "mentoria")
CUPOS_EXPERTOS_EXPLORACION = 2

N_RECOMENDACIONES = 6

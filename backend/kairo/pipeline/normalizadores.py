"""Funciones puras de limpieza y normalización. Cada una resuelve un problema de
calidad concreto de las fuentes y es fácil de probar de forma aislada."""

from __future__ import annotations

import difflib
import re
import unicodedata
from datetime import date, datetime


def sin_tildes(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def clave(texto: str) -> str:
    """Forma canónica para comparar textos: minúsculas, sin tildes ni espacios extra."""
    return re.sub(r"\s+", " ", sin_tildes(texto).lower()).strip()


# --- api-academica ---------------------------------------------------------
_CODIGO = re.compile(r"^\s*([a-zA-Z]+)[\s_\-]*(\d+)\s*$")


def normalizar_codigo_asignatura(codigo: str) -> str | None:
    """'is302', 'IS 302', 'IS_302' → 'IS-302'. Devuelve None si no es reconocible."""
    m = _CODIGO.match(codigo or "")
    return f"{m.group(1).upper()}-{m.group(2)}" if m else None


# --- api-encuestas ---------------------------------------------------------
def normalizar_horas(valor: object) -> float | None:
    """'8', '8 horas', '8h' → 8.0. Vacío → None."""
    if valor is None:
        return None
    m = re.search(r"\d+(?:[.,]\d+)?", str(valor))
    return float(m.group(0).replace(",", ".")) if m else None


def normalizar_si_no(valor: object) -> bool | None:
    if valor is None:
        return None
    if isinstance(valor, bool):
        return valor
    v = clave(str(valor))
    if v in {"si", "s", "yes", "true", "1"}:
        return True
    if v in {"no", "n", "false", "0"}:
        return False
    return None


def normalizar_modalidad(valor: object) -> str | None:
    v = clave(str(valor or ""))
    if not v:
        return None
    if v.startswith("virt") or v == "remoto":
        return "virtual"
    if v.startswith("hibrid"):
        return "hibrida"
    if v.startswith("presen"):
        return "presencial"
    return None


PALABRAS_PERFIL: dict[str, tuple[str, ...]] = {
    "DATOS": ("dato", "data", "analisis", "analitica", "inteligencia artificial", r"ia\b", r"bi\b", "cientific"),
    "SOFT": ("desarroll", "software", "program", "app", "web"),
    "CIBER": ("segur", "hacking", "ciber"),
    "CLOUD": ("cloud", "nube", "devops", "infraestructura", "aws"),
}


def normalizar_interes(texto: object) -> str | None:
    """Texto libre de la encuesta → código de perfil, por palabras clave.
    'no sé', 'N/A' o vacío → None (estudiante sin interés definido)."""
    v = " " + clave(str(texto or "")) + " "
    if not v.strip() or any(p in v for p in ("no se", "n/a", "explorando")):
        return None
    for perfil, palabras in PALABRAS_PERFIL.items():
        if any(re.search(rf"\b{p}", v) for p in palabras):
            return perfil
    return None


# --- api-oferta-formativa ---------------------------------------------------
SEMANAS_POR_MES = 4.33


def normalizar_duracion(texto: str, horas_semana: float | None, horas_semana_defecto: float) -> tuple[float, float, float, bool]:
    """Convierte '40 horas', '6 semanas' o '3 meses' en (horas_totales, semanas, horas_semana, imputado).

    - Si viene en horas: semanas = horas / horas_semana.
    - Si viene en semanas o meses: horas = semanas x horas_semana.
    - Si falta la dedicación semanal, se usa el valor por defecto del tipo (imputado=True).
    """
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*([a-zA-Záéíóú]+)", texto or "")
    if not m:
        raise ValueError(f"duración no reconocible: {texto!r}")
    valor = float(m.group(1).replace(",", "."))
    unidad = clave(m.group(2))
    imputado = horas_semana is None
    hs = float(horas_semana) if horas_semana else horas_semana_defecto
    if unidad.startswith("h"):
        horas = valor
        semanas = max(1.0, round(horas / hs, 1))
    elif unidad.startswith("sem"):
        semanas = valor
        horas = semanas * hs
    elif unidad.startswith("mes"):
        semanas = round(valor * SEMANAS_POR_MES, 1)
        horas = round(semanas * hs)
    else:
        raise ValueError(f"unidad de duración desconocida: {unidad!r}")
    return float(horas), float(semanas), round(horas / semanas, 1), imputado


# --- api-eventos -------------------------------------------------------------
FORMATOS_FECHA = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d")


def normalizar_fecha(texto: str) -> date | None:
    for fmt in FORMATOS_FECHA:
        try:
            return datetime.strptime(texto.strip(), fmt).date()
        except (ValueError, AttributeError):
            continue
    return None


# --- api-mercado-laboral -----------------------------------------------------
class NormalizadorHabilidades:
    """Mapea una habilidad escrita de cualquier forma a una competencia de la taxonomía.

    1. Limpieza: minúsculas, sin tildes, sin paréntesis ni versiones ('Python 3' → 'python').
    2. Coincidencia exacta con los sinónimos de la taxonomía.
    3. Coincidencia por contenido ('programación en Python' contiene 'python').
    4. Coincidencia difusa con difflib (umbral 0,8) para errores de digitación ('Pyhton').
    """

    UMBRAL_DIFUSO = 0.8

    def __init__(self, sinonimos: dict[str, list[str]]):
        self._sinonimo_a_comp: dict[str, str] = {}
        for comp, lista in sinonimos.items():
            for s in lista:
                self._sinonimo_a_comp[self.limpiar(s)] = comp

    @staticmethod
    def limpiar(texto: str) -> str:
        t = clave(texto)
        t = re.sub(r"\(.*?\)", "", t)
        t = re.sub(r"\b(ms|microsoft|amazon web services)\b", lambda m: "aws" if m.group(0) == "amazon web services" else "", t)
        t = re.sub(r"\b\d+(\.\d+)?\b", "", t)  # versiones: python 3, java 17
        t = re.sub(r"\b(manejo de|conocimientos en|programacion en|metodologia|consultas|contenedores|deseable|basico)\b", "", t)
        t = t.replace("-", " ").replace("/", " ")
        return re.sub(r"\s+", " ", t).strip()

    def mapear(self, texto: str) -> tuple[str | None, str]:
        """Devuelve (competencia, método) donde método es exacta | contenido | difusa | sin_mapeo."""
        t = self.limpiar(texto)
        if not t:
            return None, "sin_mapeo"
        if t in self._sinonimo_a_comp:
            return self._sinonimo_a_comp[t], "exacta"
        t_compacto = t.replace(" ", "")
        for sin, comp in self._sinonimo_a_comp.items():
            if len(sin) >= 2 and (sin.replace(" ", "") == t_compacto or re.search(rf"\b{re.escape(sin)}\b", t)):
                return comp, "contenido"
        cand = difflib.get_close_matches(t, self._sinonimo_a_comp.keys(), n=1, cutoff=self.UMBRAL_DIFUSO)
        if cand:
            return self._sinonimo_a_comp[cand[0]], "difusa"
        return None, "sin_mapeo"


# Clasificación de una oferta en un perfil según su cargo.
PALABRAS_CARGO: dict[str, tuple[str, ...]] = {
    "DATOS": ("datos", "analitica", "bi", "cientifico"),
    "CIBER": ("seguridad", "soc", "auditor", "ciber"),
    "CLOUD": ("devops", "cloud", "infraestructura", "plataformas"),
    "SOFT": ("desarroll", "software", "front", "backend", "full stack"),
}


def perfil_de_cargo(cargo: str) -> str | None:
    v = " " + clave(cargo) + " "
    for perfil, palabras in PALABRAS_CARGO.items():
        if any(re.search(rf"\b{p}", v) for p in palabras):
            return perfil
    return None

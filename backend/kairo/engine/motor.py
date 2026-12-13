"""Fachada del motor: calcula la "ruta" completa de un estudiante en un solo llamado.

Responde la pregunta principal de la vista del estudiante:
"¿Qué tan cerca estoy de mi perfil y qué hago ahora?"
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from datetime import date

from kairo.domain import reglas
from kairo.domain.models import Actividad, Asignatura, Competencia, Estudiante, OfertaLaboral, Perfil
from kairo.engine.calculos import afinidad, brecha, calcular_niveles, coincidencia_oferta, etapa_de
from kairo.engine.estrategias import estrategia_para
from kairo.engine.recomendador import Recomendador


@dataclass(frozen=True)
class Catalogo:
    """Todo lo que el motor necesita saber del mundo (lo entrega el repositorio)."""

    competencias: dict[str, Competencia]
    perfiles: dict[str, Perfil]
    asignaturas: dict[str, Asignatura]
    actividades: dict[str, Actividad]
    ofertas: list[OfertaLaboral]
    fecha_corte: date

    @property
    def creditos_totales(self) -> int:
        return sum(a.creditos for a in self.asignaturas.values())


class MotorKairo:
    def __init__(self, catalogo: Catalogo):
        self.cat = catalogo
        self._nombres_comp = {c: x.nombre for c, x in catalogo.competencias.items()}
        self._nombres_perfil = {p: x.nombre for p, x in catalogo.perfiles.items()}

    # -- piezas reutilizables -------------------------------------------------
    def niveles(self, est: Estudiante) -> dict[str, float]:
        return calcular_niveles(est, self.cat.asignaturas, self.cat.actividades)[0]

    def afinidades(self, niveles: dict[str, float]) -> dict[str, float]:
        return {p: round(afinidad(niveles, perfil.requeridos), 4) for p, perfil in self.cat.perfiles.items()}

    def objetivo(self, est: Estudiante, afinidades: dict[str, float]) -> tuple[str | None, bool]:
        """Perfil objetivo y si fue inferido. En consolidación, sin interés declarado,
        se usa el perfil con mayor afinidad (y se le dice al estudiante)."""
        if est.interes in self.cat.perfiles:
            return est.interes, False
        if etapa_de(est) == "consolidacion":
            return max(afinidades, key=lambda p: (afinidades[p], p)), True
        return None, False

    # -- resultado completo ---------------------------------------------------
    def ruta(self, est: Estudiante, horas_disponibles: float | None = None) -> dict:
        if horas_disponibles is not None:  # simulador "¿y si tuviera más tiempo?"
            est = replace(est, horas_disponibles=max(0.0, horas_disponibles), horas_imputadas=False)
        niveles, evidencias = calcular_niveles(est, self.cat.asignaturas, self.cat.actividades)
        afin = self.afinidades(niveles)
        etapa = etapa_de(est)
        objetivo, inferido = self.objetivo(est, afin)
        recomendador = Recomendador(estrategia_para(etapa), self._nombres_comp, self._nombres_perfil, self.cat.fecha_corte)
        recs = recomendador.recomendar(est, niveles, self.cat.perfiles, self.cat.actividades, objetivo)

        creditos_aprobados = sum(self.cat.asignaturas[c].creditos for c in est.asignaturas_aprobadas if c in self.cat.asignaturas)
        perfil_obj = self.cat.perfiles.get(objetivo) if objetivo else None
        resultado = {
            "estudiante": {
                "id": est.id, "semestre": est.semestre, "etapa": etapa, "interes": est.interes, "interes_anterior": est.interes_anterior,
                "horas_disponibles": est.horas_disponibles, "horas_imputadas": est.horas_imputadas, "trabaja": est.trabaja,
                "hogar": est.hogar, "modalidad_preferida": est.modalidad_preferida, "consentimiento": est.consentimiento,
                "tiene_encuesta": est.tiene_encuesta, "promedio": est.promedio,
            },
            "progreso": {
                "creditos_aprobados": creditos_aprobados, "creditos_totales": self.cat.creditos_totales,
                "porcentaje": round(creditos_aprobados / self.cat.creditos_totales, 4) if self.cat.creditos_totales else 0,
                "asignaturas_aprobadas": len(est.asignaturas_aprobadas), "asignaturas_en_curso": len(est.asignaturas_en_curso),
                "actividades_completadas": len(est.actividades_completadas),
            },
            "competencias": [
                {"codigo": c, "nombre": comp.nombre, "nivel": niveles.get(c, 0.0),
                 "requerido": perfil_obj.requeridos.get(c, 0.0) if perfil_obj else None,
                 "evidencias": [{"origen": e.origen, "id": e.id, "nombre": e.nombre, "aporte": e.aporte} for e in evidencias if e.competencia == c]}
                for c, comp in self.cat.competencias.items()
            ],
            "afinidades": [{"perfil": p, "nombre": self._nombres_perfil[p], "afinidad": a} for p, a in sorted(afin.items(), key=lambda kv: -kv[1])],
            "objetivo": {"perfil": objetivo, "nombre": self._nombres_perfil.get(objetivo) if objetivo else None, "inferido": inferido,
                         "afinidad": afin.get(objetivo) if objetivo else None,
                         "brecha": [{"competencia": c, "nombre": self._nombres_comp[c], "falta": f} for c, f in sorted(brecha(niveles, perfil_obj.requeridos).items(), key=lambda kv: -kv[1])] if perfil_obj else []},
            "recomendaciones": [asdict(r) for r in recs],
            "plan": self._resumen_plan(est, recs),
            "transferencia": self.transferencia(niveles, est),
            "ofertas_compatibles": self.ofertas_compatibles(niveles, objetivo) if etapa == "consolidacion" else [],
            "perfil_profesional": self.perfil_profesional(est, niveles, afin) if est.semestre >= reglas.SEMESTRE_PERFIL_PROFESIONAL else None,
        }
        return resultado

    def _resumen_plan(self, est: Estudiante, recs: list) -> dict:
        semestre = [r for r in recs if r.periodo == "este_semestre"]
        return {
            "horas_disponibles": est.horas_disponibles,
            "horas_plan": round(sum(r.horas_semana for r in semestre), 1),
            "este_semestre": [r.id_actividad for r in semestre],
            "siguiente_semestre": [r.id_actividad for r in recs if r.periodo == "siguiente_semestre"],
            "intersemestral": [r.id_actividad for r in recs if r.periodo == "intersemestral"],
        }

    def transferencia(self, niveles: dict[str, float], est: Estudiante) -> list[dict]:
        """Cambio de interés: qué de lo ya ganado sirve en cada perfil y cuánto del camino lleva."""
        filas = []
        for p, perfil in self.cat.perfiles.items():
            transferibles = [{"competencia": c, "nombre": self._nombres_comp[c], "aporta": round(min(niveles.get(c, 0.0), r), 2), "requerido": r}
                             for c, r in perfil.requeridos.items() if niveles.get(c, 0.0) > 0]
            filas.append({
                "perfil": p, "nombre": perfil.nombre, "afinidad": round(afinidad(niveles, perfil.requeridos), 4),
                "transferibles": sorted(transferibles, key=lambda t: -t["aporta"]),
                "es_actual": p == est.interes, "es_anterior": p == est.interes_anterior,
            })
        return sorted(filas, key=lambda f: -f["afinidad"])

    def ofertas_compatibles(self, niveles: dict[str, float], perfil: str | None, n: int = 3) -> list[dict]:
        ofertas = [o for o in self.cat.ofertas if perfil is None or o.perfil == perfil]
        evaluadas = sorted(((coincidencia_oferta(niveles, o), o) for o in ofertas), key=lambda t: (-t[0], t[1].id))[:n]
        return [{"id_oferta": o.id, "cargo": o.cargo, "empresa": o.empresa, "nivel": o.nivel, "ciudad": o.ciudad, "coincidencia": round(s, 4),
                 "le_falta": [self._nombres_comp[c] for c, r in o.requeridos.items() if niveles.get(c, 0.0) < r]} for s, o in evaluadas]

    def perfil_profesional(self, est: Estudiante, niveles: dict[str, float], afin: dict[str, float]) -> dict:
        """Resumen exportable (semestre 8 en adelante): lo que el estudiante puede mostrar a una empresa."""
        completadas = [self.cat.actividades[a] for a in est.actividades_completadas if a in self.cat.actividades]
        mejor = max(afin, key=lambda p: (afin[p], p))
        return {
            "titular": f"Estudiante de Ingeniería de Sistemas, semestre {est.semestre}, orientado a {self._nombres_perfil[est.interes or mejor]}",
            "competencias_destacadas": [{"nombre": self._nombres_comp[c], "nivel": n} for c, n in sorted(niveles.items(), key=lambda kv: -kv[1]) if n >= 2.0],
            "certificaciones": [a.nombre for a in completadas if a.tipo in ("certificacion", "diplomado")],
            "proyectos_y_retos": [a.nombre for a in completadas if a.tipo == "reto"],
            "otras_actividades": [a.nombre for a in completadas if a.tipo in ("curso", "charla", "mentoria")],
            "afinidad_principal": {"perfil": self._nombres_perfil[mejor], "afinidad": afin[mejor]},
            "aviso": "Perfil generado con datos SIMULADOS. Solo incluye competencias y logros, nunca notas.",
        }

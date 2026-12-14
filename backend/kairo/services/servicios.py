"""Servicios por rol. Cada uno responde la pregunta principal de su vista (B5).

- Estudiante:  ¿Qué tan cerca estoy de mi perfil y qué hago ahora?
- Director:    ¿Qué cubre el pensum frente a la industria, qué oferta abrir y a quién apoyar?
- Empresas:    ¿Qué estudiantes (con consentimiento) tienen las competencias que busco?
- Academias:   ¿Qué de mi catálogo tiene demanda y qué competencias no tienen oferta?
- Expertos:    ¿Qué interés generan mis charlas, mentorías y retos?
- Admin:       ¿Qué tan confiables son los datos y de dónde viene cada uno?
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import cached_property

import pandas as pd

from kairo.domain import reglas
from kairo.domain.models import Estudiante
from kairo.engine.calculos import afinidad, calcular_niveles, etapa_de
from kairo.engine.motor import MotorKairo
from kairo.repositories.repositorio import RepositorioKairo


class NoEncontrado(LookupError):
    pass


class BaseServicio:
    def __init__(self, repo: RepositorioKairo, motor: MotorKairo):
        self.repo = repo
        self.motor = motor
        self.cat = repo.catalogo()

    def _esco(self) -> dict:
        """Equivalencias con ESCO (ADR-0008), agrupadas por competencia y por perfil."""
        comp: dict[str, list[dict]] = defaultdict(list)
        perf: dict[str, list[dict]] = defaultdict(list)
        for r in self.repo.tabla("dim_competencia_esco").to_dict("records"):
            comp[r["competencia"]].append({"uri": r["esco_uri"], "etiqueta": r["esco_etiqueta"], "tipo": r["esco_tipo"]})
        for r in self.repo.tabla("dim_perfil_esco").to_dict("records"):
            perf[r["perfil"]].append({"uri": r["esco_uri"], "etiqueta": r["esco_etiqueta"], "codigo": r["codigo_esco"]})
        return {"competencias": dict(comp), "perfiles": dict(perf)}

    def _est(self, id_estudiante: str) -> Estudiante:
        est = self.repo.estudiantes().get(id_estudiante)
        if est is None:
            raise NoEncontrado(f"No existe el estudiante {id_estudiante}")
        return est


# ---------------------------------------------------------------------------
class ServicioEstudiante(BaseServicio):
    def listar(self) -> list[dict]:
        filas = []
        for est in self.repo.estudiantes().values():
            niveles = self.motor.niveles(est)
            afin = self.motor.afinidades(niveles)
            objetivo, inferido = self.motor.objetivo(est, afin)
            filas.append({"id": est.id, "semestre": est.semestre, "etapa": etapa_de(est), "interes": est.interes,
                          "objetivo": objetivo, "afinidad_objetivo": afin.get(objetivo) if objetivo else None,
                          "trabaja": est.trabaja, "horas_disponibles": est.horas_disponibles})
        return sorted(filas, key=lambda f: f["id"])

    def ruta(self, id_estudiante: str, horas: float | None = None) -> dict:
        ruta = self.motor.ruta(self._est(id_estudiante), horas)
        ruta["esco_perfiles"] = self._esco()["perfiles"]
        return ruta


# ---------------------------------------------------------------------------
class ServicioDirector(BaseServicio):
    """Métricas del programa (las mismas que se exportan a Power BI)."""

    @cached_property
    def _niveles_pensum(self) -> dict[str, float]:
        """Niveles de un egresado que aprueba todo el pensum y nada más."""
        egresado = Estudiante(id="PENSUM", semestre=10, interes=None, interes_anterior=None, horas_disponibles=0, horas_imputadas=False,
                              trabaja=False, hogar=False, modalidad_preferida=None, consentimiento=False,
                              asignaturas_aprobadas=tuple(self.cat.asignaturas))
        return calcular_niveles(egresado, self.cat.asignaturas, {})[0]

    def cobertura_pensum(self) -> list[dict]:
        niv = self._niveles_pensum
        filas = []
        for p in self.cat.perfiles.values():
            filas.append({
                "perfil": p.codigo, "nombre": p.nombre, "cobertura": round(afinidad(niv, p.requeridos), 4),
                "detalle": [{"competencia": c, "nombre": self.cat.competencias[c].nombre, "requerido": r, "pensum": round(niv.get(c, 0.0), 2),
                             "brecha": round(max(0.0, r - niv.get(c, 0.0)), 2)} for c, r in sorted(p.requeridos.items(), key=lambda kv: -kv[1])],
            })
        return sorted(filas, key=lambda f: -f["cobertura"])

    def mercado_vs_programa(self) -> list[dict]:
        req = self.repo.tabla("puente_oferta_competencia")
        n_ofertas = len(self.cat.ofertas) or 1
        demanda = req.groupby("competencia")["id_oferta"].nunique().to_dict()
        niv = self._niveles_pensum
        return sorted(
            [{"competencia": c, "nombre": comp.nombre, "demanda_mercado": round(demanda.get(c, 0) / n_ofertas, 4),
              "formacion_programa": round(niv.get(c, 0.0) / reglas.NIVEL_MAXIMO, 4)} for c, comp in self.cat.competencias.items()],
            key=lambda f: -f["demanda_mercado"])

    def brechas_por_competencia(self) -> list[dict]:
        br = self.repo.tabla("fact_brecha")
        est = self.repo.tabla("dim_estudiante")[["id_estudiante", "etapa"]]
        br = br.merge(est, on="id_estudiante")
        br = br[br.etapa == "consolidacion"]
        total = int((est.etapa == "consolidacion").sum()) or 1
        g = br.groupby("competencia").agg(estudiantes=("id_estudiante", "nunique"), brecha_promedio=("falta", "mean")).reset_index()
        return sorted([{"competencia": r.competencia, "nombre": self.cat.competencias[r.competencia].nombre, "estudiantes": int(r.estudiantes),
                        "porcentaje": round(r.estudiantes / total, 4), "brecha_promedio": round(float(r.brecha_promedio), 2)} for r in g.itertuples()],
                      key=lambda f: -f["estudiantes"])

    def intereses_por_semestre(self) -> list[dict]:
        est = self.repo.tabla("dim_estudiante")
        est["interes"] = est["interes"].fillna("SIN_DEFINIR")
        tabla = est.groupby(["semestre", "interes"]).size().unstack(fill_value=0)
        return [{"semestre": int(s), "etapa": "exploracion" if s <= reglas.ULTIMO_SEMESTRE_EXPLORACION else "consolidacion",
                 **{k: int(v) for k, v in fila.items()}} for s, fila in tabla.iterrows()]

    def disponibilidad(self) -> dict:
        est = self.repo.tabla("dim_estudiante")
        poca = est[est.horas_disponibles <= 4]
        rangos = pd.cut(est.horas_disponibles, bins=[-1, 2, 4, 8, 12, 100], labels=["0-2 h", "3-4 h", "5-8 h", "9-12 h", "13+ h"])
        return {
            "total": len(est), "poca_disponibilidad": len(poca), "trabajan": int(est.trabaja.sum()), "hogar": int(est.hogar.sum()),
            "trabaja_y_hogar": int((est.trabaja.astype(bool) & est.hogar.astype(bool)).sum()),
            "horas_imputadas": int(est.horas_imputadas.sum()),
            "por_rango": [{"rango": str(k), "estudiantes": int(v)} for k, v in rangos.value_counts(sort=False).items()],
        }

    def demanda_oferta(self, n: int = 12) -> list[dict]:
        rec = self.repo.tabla("fact_recomendacion")
        conteo = rec.groupby("id_actividad").agg(recomendada=("id_estudiante", "nunique"),
                                                 en_plan=("periodo", lambda s: int((s == "este_semestre").sum()))).reset_index()
        filas = []
        for r in conteo.itertuples():
            a = self.cat.actividades.get(r.id_actividad)
            if a:
                filas.append({"id_actividad": a.id, "nombre": a.nombre, "tipo": a.tipo, "proveedor": a.proveedor,
                              "recomendada": int(r.recomendada), "en_plan_semestre": int(r.en_plan), "cupos": a.cupos})
        return sorted(filas, key=lambda f: -f["recomendada"])[:n]

    def estudiantes_apoyo(self, n: int = 15) -> list[dict]:
        """Prioriza a quien está avanzado, lejos de su perfil y con poco tiempo."""
        filas = []
        for est in self.repo.estudiantes().values():
            if etapa_de(est) != "consolidacion":
                continue
            niv = self.motor.niveles(est)
            afin = self.motor.afinidades(niv)
            obj, _ = self.motor.objetivo(est, afin)
            a = afin[obj] if obj else 0.0
            motivos = []
            if a < 0.6:
                motivos.append(f"afinidad con su perfil de {a:.0%}")
            if est.horas_disponibles <= 4:
                motivos.append(f"solo {est.horas_disponibles:g} h/semana")
            if est.trabaja and est.hogar:
                motivos.append("trabaja y tiene hogar a cargo")
            if not est.interes:
                motivos.append("sin perfil definido")
            if motivos:
                prioridad = (1 - a) + 0.1 * est.semestre / 10 + 0.15 * (est.horas_disponibles <= 4) + 0.1 * (est.trabaja and est.hogar)
                filas.append({"id": est.id, "semestre": est.semestre, "perfil": obj, "afinidad": round(a, 4), "horas": est.horas_disponibles,
                              "motivos": motivos, "prioridad": round(prioridad, 3)})
        return sorted(filas, key=lambda f: -f["prioridad"])[:n]

    def resumen(self) -> dict:
        est = self.repo.tabla("dim_estudiante")
        afin = self.repo.tabla("fact_afinidad")
        obj = afin[afin.es_objetivo.astype(bool)]
        return {
            "kpis": {
                "estudiantes": len(est), "con_interes": int(est.interes.notna().sum()),
                "exploracion": int((est.etapa == "exploracion").sum()), "consolidacion": int((est.etapa == "consolidacion").sum()),
                "afinidad_promedio_objetivo": round(float(obj.afinidad.mean()), 4) if len(obj) else None,
                "trabajan": int(est.trabaja.sum()), "ofertas_laborales": len(self.cat.ofertas), "actividades": len(self.cat.actividades),
            },
            "perfiles": [{"codigo": p.codigo, "nombre": p.nombre, "n_ofertas": p.n_ofertas, "requeridos": p.requeridos} for p in self.cat.perfiles.values()],
            "cobertura_pensum": self.cobertura_pensum(),
            "mercado_vs_programa": self.mercado_vs_programa(),
            "brechas": self.brechas_por_competencia(),
            "intereses": self.intereses_por_semestre(),
            "disponibilidad": self.disponibilidad(),
            "demanda_oferta": self.demanda_oferta(),
            "apoyo": self.estudiantes_apoyo(),
            "aviso": "Métricas calculadas sobre datos SIMULADOS.",
        }


# ---------------------------------------------------------------------------
class ServicioEmpresas(BaseServicio):
    """Solo estudiantes con consentimiento (Ley 1581 de 2012), solo competencias y logros: nunca notas.

    Minimización de datos: no se comparten el semestre exacto, el interés declarado, la modalidad,
    las horas ni la situación laboral o de hogar. Solo una banda de avance.
    """

    CAMPOS_PERMITIDOS = frozenset({"id", "avance", "competencias", "afinidades", "certificaciones", "retos"})

    @staticmethod
    def banda_avance(semestre: int) -> str:
        return "Semestres 5 a 7 (prácticas)" if semestre < 8 else "Semestres 8 a 10 (por graduarse)"

    def talento(self) -> list[dict]:
        filas = []
        for est in self.repo.estudiantes().values():
            if not est.consentimiento or est.semestre < 5:
                continue
            niv = self.motor.niveles(est)
            afin = self.motor.afinidades(niv)
            completadas = [self.cat.actividades[a] for a in est.actividades_completadas if a in self.cat.actividades]
            filas.append({
                "id": est.id, "avance": self.banda_avance(est.semestre),
                "competencias": {c: n for c, n in niv.items() if n > 0},  # niveles parciales cuentan; el umbral es solo visual
                "afinidades": afin,
                "certificaciones": [a.nombre for a in completadas if a.tipo in ("certificacion", "diplomado")],
                "retos": [a.nombre for a in completadas if a.tipo == "reto"],
            })
        return sorted(filas, key=lambda f: -max(f["afinidades"].values()))

    def ofertas(self) -> list[dict]:
        return [{"id_oferta": o.id, "cargo": o.cargo, "empresa": o.empresa, "nivel": o.nivel, "ciudad": o.ciudad, "perfil": o.perfil,
                 "competencias": o.requeridos} for o in self.cat.ofertas]

    def resumen(self) -> dict:
        todos = self.repo.estudiantes().values()
        return {"talento": self.talento(), "ofertas": self.ofertas(),
                "privacidad": {"elegibles": sum(1 for e in todos if e.semestre >= 5),
                               "con_consentimiento": sum(1 for e in todos if e.semestre >= 5 and e.consentimiento)},
                "competencias": {c: x.nombre for c, x in self.cat.competencias.items()},
                "perfiles": {p: x.nombre for p, x in self.cat.perfiles.items()},
                "aviso": "Solo se muestran estudiantes que autorizaron compartir su perfil. Datos SIMULADOS."}


# ---------------------------------------------------------------------------
class ServicioAcademias(BaseServicio):
    def resumen(self) -> dict:
        rec = self.repo.tabla("fact_recomendacion")
        por_act = rec.groupby("id_actividad")["id_estudiante"].nunique().to_dict()
        en_plan = rec[rec.periodo == "este_semestre"].groupby("id_actividad")["id_estudiante"].nunique().to_dict()
        catalogo = [{"id_actividad": a.id, "nombre": a.nombre, "tipo": a.tipo, "proveedor": a.proveedor, "modalidad": a.modalidad,
                     "horas_totales": a.horas_totales, "semanas": a.semanas, "horas_semana": a.horas_semana, "costo_cop": a.costo_cop,
                     "competencias": [self.cat.competencias[c].nombre for c in a.aportes], "origen": a.origen,
                     "demanda_proyectada": int(por_act.get(a.id, 0)), "en_plan_semestre": int(en_plan.get(a.id, 0))}
                    for a in self.cat.actividades.values() if a.origen == "oferta"]
        oferta_por_comp = Counter(c for a in self.cat.actividades.values() for c in a.aportes)
        br = self.repo.tabla("fact_brecha").groupby("competencia")["id_estudiante"].nunique().to_dict()
        sin_oferta = sorted([{"competencia": c, "nombre": x.nombre, "estudiantes_con_brecha": int(br.get(c, 0)), "actividades_que_la_cubren": oferta_por_comp.get(c, 0)}
                             for c, x in self.cat.competencias.items()],
                            # prioridad = estudiantes con brecha por cada actividad que la cubre (+1 para no dividir por cero)
                            key=lambda f: -f["estudiantes_con_brecha"] / (f["actividades_que_la_cubren"] + 1))
        return {"catalogo": sorted(catalogo, key=lambda f: -f["demanda_proyectada"]), "oportunidades": sin_oferta[:6],
                "aviso": "Demanda proyectada = estudiantes a quienes Kairo recomienda la actividad. Datos SIMULADOS."}


# ---------------------------------------------------------------------------
class ServicioExpertos(BaseServicio):
    def resumen(self) -> dict:
        rec = self.repo.tabla("fact_recomendacion")
        por_act = rec.groupby("id_actividad")["id_estudiante"].nunique().to_dict()
        eventos = []
        for a in self.cat.actividades.values():
            if a.origen != "evento":
                continue
            interes = int(por_act.get(a.id, 0))
            futura = a.fecha is not None and a.fecha >= self.cat.fecha_corte.isoformat()
            eventos.append({"id_actividad": a.id, "tema": a.nombre, "tipo": a.tipo, "experto": a.proveedor, "fecha": a.fecha, "cupos": a.cupos,
                            "modalidad": a.modalidad, "competencias": [self.cat.competencias[c].nombre for c in a.aportes],
                            "estado": "programado" if futura else "realizado", "interes_proyectado": interes,
                            "ocupacion_proyectada": round(interes / a.cupos, 3) if a.cupos and futura else None})
        temas = defaultdict(int)
        for b in self.repo.tabla("fact_brecha").itertuples():
            temas[b.competencia] += 1
        return {"eventos": sorted(eventos, key=lambda e: (e["estado"] != "programado", e["fecha"] or "")),
                "temas_sugeridos": [{"competencia": c, "nombre": self.cat.competencias[c].nombre, "estudiantes_con_brecha": n}
                                    for c, n in sorted(temas.items(), key=lambda kv: -kv[1])[:5]],
                "fecha_corte": self.cat.fecha_corte.isoformat(), "aviso": "Expertos y eventos SIMULADOS."}


# ---------------------------------------------------------------------------
class ServicioAdmin(BaseServicio):
    def resumen(self) -> dict:
        tablas = {}
        if hasattr(self.repo, "tablas"):
            for t in self.repo.tablas():
                tablas[t] = len(self.repo.tabla(t))
        meta = dict(self.repo.tabla("meta").itertuples(index=False, name=None))
        return {"calidad": self.repo.tabla("calidad_fuente").to_dict("records"),
                "detalle": self.repo.tabla("calidad_detalle").to_dict("records"),
                "linaje": self.repo.tabla("linaje").to_dict("records"),
                "esco": self._esco(), "competencias": dict(self.repo.tabla("dim_competencia")[["codigo", "nombre"]].itertuples(index=False, name=None)),
                "perfiles": dict(self.repo.tabla("dim_perfil")[["codigo", "nombre"]].itertuples(index=False, name=None)),
                "tablas": tablas, "meta": meta}

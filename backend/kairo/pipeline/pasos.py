"""Pasos del ETL encadenados (patrón Pipeline / cadena de responsabilidad).

Cada paso recibe el contexto, hace UNA cosa y lo deja listo para el siguiente.
Se pueden probar por separado y agregar pasos nuevos sin tocar los demás.
"""

from __future__ import annotations

import json
import logging
import sqlite3
import time
from abc import ABC, abstractmethod
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from kairo.domain import reglas
from kairo.domain.models import OfertaLaboral
from kairo.engine.calculos import derivar_requisitos
from kairo.pipeline.adaptadores import AdaptadorFuente, ClienteHTTP, ContextoTransformacion, FabricaAdaptadores, Tablas
from kairo.pipeline.calidad import ReporteCalidad

log = logging.getLogger("kairo.pipeline")


@dataclass
class ContextoPipeline:
    cliente: ClienteHTTP
    ruta_almacen: Path
    adaptadores: list[AdaptadorFuente] = field(default_factory=FabricaAdaptadores.crear_todos)
    crudos: dict[str, Any] = field(default_factory=dict)
    tablas: Tablas = field(default_factory=dict)
    reporte: ReporteCalidad = field(default_factory=ReporteCalidad)
    traduccion: ContextoTransformacion = field(default_factory=ContextoTransformacion)
    tiempos: dict[str, float] = field(default_factory=dict)


class Paso(ABC):
    nombre: str

    @abstractmethod
    def ejecutar(self, ctx: ContextoPipeline) -> None: ...


class Pipeline:
    def __init__(self, pasos: list[Paso]):
        self.pasos = pasos

    def ejecutar(self, ctx: ContextoPipeline) -> ContextoPipeline:
        for paso in self.pasos:
            inicio = time.perf_counter()
            paso.ejecutar(ctx)
            ctx.tiempos[paso.nombre] = round(time.perf_counter() - inicio, 3)
            log.info("Paso %-12s listo en %.2f s", paso.nombre, ctx.tiempos[paso.nombre])
        return ctx


# ---------------------------------------------------------------------------
class PasoExtraer(Paso):
    nombre = "extraer"

    def ejecutar(self, ctx: ContextoPipeline) -> None:
        for a in ctx.adaptadores:
            ctx.crudos[a.nombre] = a.extraer(ctx.cliente)


class PasoTransformar(Paso):
    """Valida y normaliza cada fuente con su adaptador."""

    nombre = "transformar"

    def ejecutar(self, ctx: ContextoPipeline) -> None:
        for a in ctx.adaptadores:
            for tabla, filas in a.transformar(ctx.crudos[a.nombre], ctx.reporte, ctx.traduccion).items():
                ctx.tablas.setdefault(tabla, []).extend(filas)


class PasoIntegrar(Paso):
    """Cruza fuentes: une estudiante académico + encuesta y verifica integridad referencial."""

    nombre = "integrar"

    def ejecutar(self, ctx: ContextoPipeline) -> None:
        rep = ctx.reporte
        encuesta = {e["id_estudiante"]: e for e in ctx.tablas.pop("encuesta", [])}
        base = ctx.tablas.pop("dim_estudiante_base")
        ids = {e["id_estudiante"] for e in base}
        for sobrante in set(encuesta) - ids:
            rep.registrar("api-encuestas", "respuesta de estudiante inexistente", "estudiante", "descartado", sobrante)
        estudiantes = []
        for e in base:
            enc = encuesta.get(e["id_estudiante"])
            if enc is None:
                rep.registrar("api-encuestas", "estudiante sin encuesta (valores por defecto)", "respuesta", "imputado", e["id_estudiante"])
                enc = {"interes": None, "interes_anterior": None, "horas_disponibles": reglas.HORAS_POR_DEFECTO, "horas_imputadas": True,
                       "trabaja": False, "hogar": False, "modalidad_preferida": None, "consentimiento": False}
            etapa = "exploracion" if e["semestre"] <= reglas.ULTIMO_SEMESTRE_EXPLORACION else "consolidacion"
            estudiantes.append({**e, "etapa": etapa, **{k: v for k, v in enc.items() if k != "id_estudiante"}, "tiene_encuesta": e["id_estudiante"] in encuesta})
        ctx.tablas["dim_estudiante"] = estudiantes

        actividades = {a["id_actividad"] for a in ctx.tablas["dim_actividad"]}
        validas = []
        for x in ctx.tablas["fact_actividad_completada"]:
            if x["id_actividad"] not in actividades or x["id_estudiante"] not in ids:
                rep.registrar("api-academica", "actividad completada sin referencia válida", "extension", "descartado", x)
                continue
            validas.append(x)
        ctx.tablas["fact_actividad_completada"] = validas
        ctx.tablas["fact_historial"] = [h for h in ctx.tablas["fact_historial"] if h["id_estudiante"] in ids]


class PasoRequisitosPerfil(Paso):
    """Deriva el nivel que exige cada perfil desde la frecuencia de cada competencia en las ofertas."""

    nombre = "requisitos"

    def ejecutar(self, ctx: ContextoPipeline) -> None:
        comps: dict[str, dict[str, float]] = {}
        for r in ctx.tablas["puente_oferta_competencia"]:
            comps.setdefault(r["id_oferta"], {})[r["competencia"]] = r["nivel_requerido"]
        ofertas = [OfertaLaboral(o["id_oferta"], o["cargo"], o["empresa"], o["nivel"], o["ciudad"], o["perfil"], comps.get(o["id_oferta"], {}))
                   for o in ctx.tablas["dim_oferta_laboral"]]
        perfiles = [p["codigo"] for p in ctx.tablas["dim_perfil"]]
        req = derivar_requisitos(ofertas, perfiles)
        ctx.tablas["fact_requerimiento_perfil"] = [
            {"perfil": p, "competencia": c, "frecuencia": f, "requerido": r.requeridos.get(c, 0.0), "n_ofertas": r.n_ofertas}
            for p, r in req.items() for c, f in sorted(r.frecuencias.items())
        ]
        for p in ctx.tablas["dim_perfil"]:
            p["n_ofertas"] = req[p["codigo"]].n_ofertas


class PasoCargar(Paso):
    """Escribe el modelo dimensional, el reporte de calidad y el linaje en SQLite."""

    nombre = "cargar"

    LINAJE = {
        "dim_competencia": ("taxonomia-competencias", "/competencias", "copia directa"),
        "dim_perfil": ("taxonomia-competencias + api-mercado-laboral", "/perfiles, /ofertas", "n_ofertas = ofertas clasificadas por cargo"),
        "dim_competencia_esco": ("taxonomia-competencias", "/competencias", "enlace con ESCO v1.2.0, verificado en la API oficial (ADR-0008)"),
        "dim_perfil_esco": ("taxonomia-competencias", "/perfiles", "ocupación ESCO v1.2.0 y su código ISCO-08 (ADR-0008)"),
        "dim_asignatura": ("api-academica", "/asignaturas", "copia directa"),
        "puente_asignatura_competencia": ("api-academica", "/asignaturas", "aportes del microcurrículo"),
        "dim_estudiante": ("api-academica + api-encuestas", "/estudiantes, /respuestas", "interés por palabras clave; horas y modalidad normalizadas; imputación por defecto"),
        "fact_historial": ("api-academica", "/historial (paginado)", "códigos normalizados; duplicados y notas fuera de rango descartados"),
        "fact_actividad_completada": ("api-academica", "/extension", "integridad referencial con dim_actividad"),
        "dim_actividad": ("api-oferta-formativa + api-eventos", "/catalogo, /eventos", "duración a horas y semanas; fechas a ISO 8601"),
        "puente_actividad_competencia": ("api-oferta-formativa + api-eventos", "/catalogo, /eventos", "nombre → código de competencia; aporte según tipo (APORTE_POR_TIPO)"),
        "dim_oferta_laboral": ("api-mercado-laboral", "/ofertas (paginado)", "perfil por palabras clave del cargo"),
        "puente_oferta_competencia": ("api-mercado-laboral", "/ofertas", "habilidad → competencia (exacta, contenido o difusa)"),
        "fact_requerimiento_perfil": ("api-mercado-laboral", "/ofertas", "requerido = redondeo a 0,5 de 3 × frecuencia"),
    }

    def ejecutar(self, ctx: ContextoPipeline) -> None:
        ctx.ruta_almacen.parent.mkdir(parents=True, exist_ok=True)
        if ctx.ruta_almacen.exists():
            ctx.ruta_almacen.unlink()
        with closing(sqlite3.connect(ctx.ruta_almacen)) as con, con:
            for nombre, filas in ctx.tablas.items():
                pd.DataFrame(filas).to_sql(nombre, con, index=False)
            pd.DataFrame(ctx.reporte.resumen()).to_sql("calidad_fuente", con, index=False)
            pd.DataFrame(ctx.reporte.detalle()).to_sql("calidad_detalle", con, index=False)
            pd.DataFrame([{"tabla": t, "fuente": f, "endpoint": e, "transformaciones": tr} for t, (f, e, tr) in self.LINAJE.items()]).to_sql("linaje", con, index=False)
            pd.DataFrame([("fecha_corte", ctx.traduccion.fecha_corte.isoformat()), ("generado", time.strftime("%Y-%m-%d %H:%M")),
                          ("aviso", "Datos SIMULADOS")], columns=["clave", "valor"]).to_sql("meta", con, index=False)


class PasoHechosAnaliticos(Paso):
    """Corre el motor sobre todos los estudiantes y guarda los hechos para el tablero y Power BI."""

    nombre = "hechos"

    def ejecutar(self, ctx: ContextoPipeline) -> None:
        from kairo.engine.motor import MotorKairo
        from kairo.repositories.repositorio import RepositorioSQLite

        repo = RepositorioSQLite(ctx.ruta_almacen)
        motor = MotorKairo(repo.catalogo())
        niveles, afin, recs, brechas = [], [], [], []
        for est in repo.estudiantes().values():
            ruta = motor.ruta(est)
            obj = ruta["objetivo"]["perfil"]
            for c in ruta["competencias"]:
                niveles.append({"id_estudiante": est.id, "competencia": c["codigo"], "nivel": c["nivel"]})
            for a in ruta["afinidades"]:
                afin.append({"id_estudiante": est.id, "perfil": a["perfil"], "afinidad": a["afinidad"], "es_objetivo": a["perfil"] == obj})
            for i, r in enumerate(ruta["recomendaciones"], start=1):
                recs.append({"id_estudiante": est.id, "id_actividad": r["id_actividad"], "posicion": i, "puntaje": round(r["puntaje"], 3),
                             "periodo": r["periodo"], "perfil_beneficiado": r["perfil_beneficiado"]})
            for b in ruta["objetivo"]["brecha"]:
                brechas.append({"id_estudiante": est.id, "perfil": obj, "competencia": b["competencia"], "falta": b["falta"]})
        with closing(sqlite3.connect(ctx.ruta_almacen)) as con, con:
            pd.DataFrame(niveles).to_sql("fact_nivel_competencia", con, index=False)
            pd.DataFrame(afin).to_sql("fact_afinidad", con, index=False)
            pd.DataFrame(recs).to_sql("fact_recomendacion", con, index=False)
            pd.DataFrame(brechas).to_sql("fact_brecha", con, index=False)
            pd.DataFrame([{"tabla": t, "fuente": "motor Kairo", "endpoint": "-", "transformaciones": d} for t, d in [
                ("fact_nivel_competencia", "nivel = mín(3, Σ aportes)"), ("fact_afinidad", "afinidad = Σ mín(nivel, requerido) ÷ Σ requerido"),
                ("fact_recomendacion", "puntaje = cierre × etapa × modalidad × carga"), ("fact_brecha", "requerido − nivel, si es positivo")]]
            ).to_sql("linaje", con, index=False, if_exists="append")


def pasos_estandar() -> list[Paso]:
    return [PasoExtraer(), PasoTransformar(), PasoIntegrar(), PasoRequisitosPerfil(), PasoCargar(), PasoHechosAnaliticos()]


def guardar_reporte_json(ctx: ContextoPipeline, ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps({"resumen": ctx.reporte.resumen(), "detalle": ctx.reporte.detalle(), "tiempos": ctx.tiempos}, ensure_ascii=False, indent=1), encoding="utf-8")

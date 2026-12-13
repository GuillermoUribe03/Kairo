"""Repositorio de Kairo.

El motor y los servicios dependen de la abstracción ``RepositorioKairo`` (inversión
de dependencias), no de SQLite. Cambiar el almacén a DuckDB o PostgreSQL es escribir
otra implementación, sin tocar el motor.
"""

from __future__ import annotations

import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import date
from functools import cached_property
from pathlib import Path
from typing import Protocol

import pandas as pd

from kairo.domain.models import Actividad, Asignatura, Competencia, Estudiante, OfertaLaboral, Perfil
from kairo.engine.motor import Catalogo


class RepositorioKairo(Protocol):
    def catalogo(self) -> Catalogo: ...

    def estudiantes(self) -> dict[str, Estudiante]: ...

    def tabla(self, nombre: str) -> pd.DataFrame: ...


class RepositorioSQLite:
    """Lee el modelo dimensional de SQLite y lo convierte en objetos de dominio (en memoria)."""

    def __init__(self, ruta: Path):
        if not Path(ruta).exists():
            raise FileNotFoundError(f"No existe el almacén {ruta}. Ejecuta el pipeline: python run.py --solo-pipeline")
        self.ruta = Path(ruta)

    def tabla(self, nombre: str) -> pd.DataFrame:
        with closing(sqlite3.connect(self.ruta)) as con, con:
            return pd.read_sql_query(f'SELECT * FROM "{nombre}"', con)  # noqa: S608 (nombre interno, no viene del usuario)

    def tablas(self) -> list[str]:
        with closing(sqlite3.connect(self.ruta)) as con, con:
            return [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]

    @cached_property
    def _catalogo(self) -> Catalogo:
        comp = {r.codigo: Competencia(r.codigo, r.nombre, r.descripcion) for r in self.tabla("dim_competencia").itertuples()}
        req: dict[str, dict[str, float]] = defaultdict(dict)
        for r in self.tabla("fact_requerimiento_perfil").itertuples():
            if r.requerido > 0:
                req[r.perfil][r.competencia] = float(r.requerido)
        perfiles = {r.codigo: Perfil(r.codigo, r.nombre, dict(req[r.codigo]), int(r.n_ofertas)) for r in self.tabla("dim_perfil").itertuples()}

        ap_asig: dict[str, dict[str, float]] = defaultdict(dict)
        for r in self.tabla("puente_asignatura_competencia").itertuples():
            ap_asig[r.codigo_asignatura][r.competencia] = float(r.aporte)
        asignaturas = {r.codigo: Asignatura(r.codigo, r.nombre, int(r.semestre), int(r.creditos), dict(ap_asig[r.codigo])) for r in self.tabla("dim_asignatura").itertuples()}

        ap_act: dict[str, dict[str, float]] = defaultdict(dict)
        for r in self.tabla("puente_actividad_competencia").itertuples():
            ap_act[r.id_actividad][r.competencia] = float(r.aporte)
        actividades = {
            r.id_actividad: Actividad(
                id=r.id_actividad, nombre=r.nombre, proveedor=r.proveedor, tipo=r.tipo, horas_totales=float(r.horas_totales),
                semanas=float(r.semanas), horas_semana=float(r.horas_semana), modalidad=r.modalidad, horario_fijo=bool(r.horario_fijo),
                costo_cop=int(r.costo_cop), aportes=dict(ap_act[r.id_actividad]), origen=r.origen,
                fecha=r.fecha if isinstance(r.fecha, str) else None, cupos=int(r.cupos) if pd.notna(r.cupos) else None)
            for r in self.tabla("dim_actividad").itertuples()
        }

        req_of: dict[str, dict[str, float]] = defaultdict(dict)
        orig: dict[str, list[str]] = defaultdict(list)
        for r in self.tabla("puente_oferta_competencia").itertuples():
            req_of[r.id_oferta][r.competencia] = float(r.nivel_requerido)
            orig[r.id_oferta].append(r.habilidades_originales)
        ofertas = [OfertaLaboral(r.id_oferta, r.cargo, r.empresa, r.nivel, r.ciudad, r.perfil if isinstance(r.perfil, str) else None,
                                 dict(req_of[r.id_oferta]), tuple(orig[r.id_oferta])) for r in self.tabla("dim_oferta_laboral").itertuples()]
        meta = dict(self.tabla("meta").itertuples(index=False, name=None))
        return Catalogo(comp, perfiles, asignaturas, actividades, ofertas, date.fromisoformat(meta["fecha_corte"]))

    def catalogo(self) -> Catalogo:
        return self._catalogo

    @cached_property
    def _estudiantes(self) -> dict[str, Estudiante]:
        hist = self.tabla("fact_historial")
        aprobadas = hist[hist.estado == "APROBADA"].groupby("id_estudiante")["codigo_asignatura"].apply(tuple).to_dict()
        en_curso = hist[hist.estado == "EN CURSO"].groupby("id_estudiante")["codigo_asignatura"].apply(tuple).to_dict()
        promedio = hist.dropna(subset=["nota"]).groupby("id_estudiante")["nota"].mean().round(2).to_dict()
        hechas = self.tabla("fact_actividad_completada").groupby("id_estudiante")["id_actividad"].apply(tuple).to_dict()
        resultado = {}
        for r in self.tabla("dim_estudiante").itertuples():
            resultado[r.id_estudiante] = Estudiante(
                id=r.id_estudiante, semestre=int(r.semestre), interes=r.interes if isinstance(r.interes, str) else None,
                interes_anterior=r.interes_anterior if isinstance(r.interes_anterior, str) else None,
                horas_disponibles=float(r.horas_disponibles), horas_imputadas=bool(r.horas_imputadas), trabaja=bool(r.trabaja),
                hogar=bool(r.hogar), modalidad_preferida=r.modalidad_preferida if isinstance(r.modalidad_preferida, str) else None,
                consentimiento=bool(r.consentimiento), asignaturas_aprobadas=aprobadas.get(r.id_estudiante, ()),
                asignaturas_en_curso=en_curso.get(r.id_estudiante, ()), actividades_completadas=hechas.get(r.id_estudiante, ()),
                promedio=promedio.get(r.id_estudiante), tiene_encuesta=bool(r.tiene_encuesta))
        return resultado

    def estudiantes(self) -> dict[str, Estudiante]:
        return self._estudiantes

"""Exporta el modelo dimensional (CSV para Power BI) y el snapshot JSON del frontend.

El snapshot se genera con los MISMOS servicios que usa la API (ADR-0003),
así la demo estática muestra exactamente lo que calcularía el motor.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

from kairo import config
from kairo.engine.motor import MotorKairo
from kairo.repositories.repositorio import RepositorioSQLite
from kairo.services import servicios as s

TABLAS_POWERBI = [
    "dim_competencia", "dim_perfil", "dim_competencia_esco", "dim_perfil_esco", "dim_asignatura", "dim_actividad", "dim_estudiante", "dim_oferta_laboral",
    "puente_asignatura_competencia", "puente_actividad_competencia", "puente_oferta_competencia",
    "fact_historial", "fact_actividad_completada", "fact_requerimiento_perfil", "fact_nivel_competencia",
    "fact_afinidad", "fact_recomendacion", "fact_brecha", "calidad_fuente", "calidad_detalle", "linaje",
]


def exportar_powerbi(ruta_db: Path, destino: Path = config.POWERBI_DIR) -> list[Path]:
    """Un CSV UTF-8 con BOM por tabla (Power BI y Excel detectan bien las tildes)."""
    salida = destino / "datos"
    salida.mkdir(parents=True, exist_ok=True)
    archivos = []
    with closing(sqlite3.connect(ruta_db)) as con, con:
        for t in TABLAS_POWERBI:
            df = pd.read_sql_query(f'SELECT * FROM "{t}"', con)  # noqa: S608
            if t == "fact_historial":
                df = df.drop(columns=["nota"])  # Power BI del director no necesita notas individuales
            ruta = salida / f"{t}.csv"
            df.to_csv(ruta, index=False, encoding="utf-8-sig", lineterminator="\n")
            archivos.append(ruta)
    return archivos


def _escribir(ruta: Path, datos: object) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":"), default=str), encoding="utf-8")


def exportar_snapshot(ruta_db: Path, destino: Path = config.SNAPSHOT_DIR) -> int:
    repo = RepositorioSQLite(ruta_db)
    motor = MotorKairo(repo.catalogo())
    if destino.exists():
        shutil.rmtree(destino)
    est = s.ServicioEstudiante(repo, motor)
    lista = est.listar()
    _escribir(destino / "estudiantes.json", lista)
    for fila in lista:
        _escribir(destino / "estudiantes" / f"{fila['id']}.json", est.ruta(fila["id"]))
    _escribir(destino / "director.json", s.ServicioDirector(repo, motor).resumen())
    _escribir(destino / "empresas.json", s.ServicioEmpresas(repo, motor).resumen())
    _escribir(destino / "academias.json", s.ServicioAcademias(repo, motor).resumen())
    _escribir(destino / "expertos.json", s.ServicioExpertos(repo, motor).resumen())
    _escribir(destino / "admin.json", s.ServicioAdmin(repo, motor).resumen())
    return len(lista)


def exportar_metricas_director(ruta_db: Path, destino: Path = config.POWERBI_DIR) -> None:
    """Métricas agregadas que calcula el motor (para no reimplementarlas en DAX)."""
    repo = RepositorioSQLite(ruta_db)
    director = s.ServicioDirector(repo, MotorKairo(repo.catalogo()))
    salida = destino / "datos"
    filas = [{"perfil": c["perfil"], "nombre_perfil": c["nombre"], "cobertura_perfil": c["cobertura"], **d} for c in director.cobertura_pensum() for d in c["detalle"]]
    tablas = {
        "agg_cobertura_pensum": pd.DataFrame(filas),
        "agg_mercado_vs_programa": pd.DataFrame(director.mercado_vs_programa()),
        "agg_estudiantes_apoyo": pd.DataFrame([{**a, "motivos": "; ".join(a["motivos"])} for a in director.estudiantes_apoyo(n=200)]),
    }
    for nombre, df in tablas.items():
        df.to_csv(salida / f"{nombre}.csv", index=False, encoding="utf-8-sig", lineterminator="\n")


def exportar_todo(ruta_db: Path = config.WAREHOUSE_PATH) -> None:
    exportar_powerbi(ruta_db)
    exportar_metricas_director(ruta_db)
    exportar_snapshot(ruta_db)

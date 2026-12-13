"""Pipeline: normalizadores, adaptadores y ejecución completa contra las APIs simuladas."""

from __future__ import annotations

import json
import runpy
import sqlite3
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from kairo.pipeline import normalizadores as nz
from kairo.pipeline.adaptadores import AdaptadorAcademica, AdaptadorMercadoLaboral, ContextoTransformacion, FabricaAdaptadores
from kairo.pipeline.calidad import ReporteCalidad
from kairo.pipeline.pasos import ContextoPipeline, Pipeline, pasos_estandar
from kairo_mock.app import create_mock_app, reset_cache

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(("crudo", "limpio"), [("IS-302", "IS-302"), ("is302", "IS-302"), ("IS 302", "IS-302"), ("IS_302", "IS-302"), ("??", None)])
def test_normaliza_codigo_asignatura(crudo, limpio):
    assert nz.normalizar_codigo_asignatura(crudo) == limpio


@pytest.mark.parametrize(("crudo", "horas"), [("8", 8.0), ("8 horas", 8.0), ("8h", 8.0), ("", None), (None, None), ("7,5", 7.5)])
def test_normaliza_horas(crudo, horas):
    assert nz.normalizar_horas(crudo) == horas


@pytest.mark.parametrize(("crudo", "perfil"), [
    ("Ciencia de datos", "DATOS"), ("me gusta el análisis de datos y la IA", "DATOS"), ("BI", "DATOS"), ("Desarrollo web", "SOFT"),
    ("hacking ético", "CIBER"), ("infraestructura en la nube", "CLOUD"), ("no sé", None), ("", None), (None, None), ("N/A", None),
])
def test_normaliza_interes(crudo, perfil):
    assert nz.normalizar_interes(crudo) == perfil


def test_interes_no_confunde_subcadenas():
    assert nz.normalizar_interes("me gusta todo, estoy bien") is None  # "bien" no es "BI"


@pytest.mark.parametrize(("texto", "hsem", "esperado"), [
    ("40 horas", 5, (40.0, 8.0, 5.0, False)),
    ("6 semanas", 5, (30.0, 6.0, 5.0, False)),
    ("2 meses", 6, (52.0, 8.7, 6.0, False)),
    ("16 horas", None, (16.0, 4.0, 4.0, True)),  # sin dedicación: se imputa la del tipo
])
def test_normaliza_duracion(texto, hsem, esperado):
    assert nz.normalizar_duracion(texto, hsem, 4.0) == esperado


def test_duracion_invalida():
    with pytest.raises(ValueError):
        nz.normalizar_duracion("pronto", None, 4)


@pytest.mark.parametrize(("texto", "fecha"), [("2026-10-02", date(2026, 10, 2)), ("02/10/2026", date(2026, 10, 2)), ("02-10-2026", date(2026, 10, 2)),
                                               ("2026/10/02", date(2026, 10, 2)), ("mañana", None)])
def test_normaliza_fecha(texto, fecha):
    assert nz.normalizar_fecha(texto) == fecha


@pytest.fixture
def normalizador():
    tax = json.loads((ROOT / "data" / "sources" / "taxonomia-competencias.json").read_text(encoding="utf-8"))
    return nz.NormalizadorHabilidades({c["codigo"]: [c["nombre"], *c["sinonimos"]] for c in tax["competencias"]})


@pytest.mark.parametrize(("habilidad", "comp", "metodo"), [
    ("Python", "PROG", "exacta"), ("Python 3", "PROG", "exacta"), ("PYTHON (deseable)", "PROG", "exacta"), ("programación en Python", "PROG", "exacta"),
    ("Pyhton", "PROG", "difusa"), ("SQL Server", "BD", "contenido"), ("PowerBI", "BI", "contenido"), ("MS Power BI", "BI", "exacta"),
    ("Amazon Web Services", "NUBE", "exacta"), ("git/GitHub", "ISW", "contenido"), ("ciber seguridad", "SEG", "contenido"),
    ("machine-learning", "ML", "exacta"), ("licencia de conducción", None, "sin_mapeo"),
])
def test_normalizador_de_habilidades(normalizador, habilidad, comp, metodo):
    assert normalizador.mapear(habilidad) == (comp, metodo)


def test_perfil_de_cargo():
    assert nz.perfil_de_cargo("Analista SOC") == "CIBER"
    assert nz.perfil_de_cargo("Científico de datos junior") == "DATOS"
    assert nz.perfil_de_cargo("Ingeniero DevOps junior") == "CLOUD"
    assert nz.perfil_de_cargo("Desarrollador backend") == "SOFT"
    assert nz.perfil_de_cargo("Chef") is None


def test_adaptador_academica_corrige_y_descarta():
    rep = ReporteCalidad()
    crudo = {
        "asignaturas": [{"codigo": "IS-101", "nombre": "A", "semestre": 1, "creditos": 3, "aportes_competencias": {"PROG": 0.5}}],
        "estudiantes": [{"id_estudiante": "E1", "programa": "P", "semestre_actual": 2, "periodo_ingreso": "2026-1"}],
        "historial": [
            {"id_estudiante": "E1", "codigo_asignatura": "is101", "periodo": "2026-1", "nota": 4.0, "estado": "APROBADA"},
            {"id_estudiante": "E1", "codigo_asignatura": "IS 101", "periodo": "2026-1", "nota": 4.0, "estado": "APROBADA"},  # duplicado
            {"id_estudiante": "E1", "codigo_asignatura": "IS-999", "periodo": "2026-1", "nota": 4.0, "estado": "APROBADA"},  # no existe
            {"id_estudiante": "E1", "codigo_asignatura": "IS-101", "periodo": "2026-2", "nota": 50.0, "estado": "APROBADA"},  # fuera de rango
        ],
        "extension": [],
    }
    tablas = AdaptadorAcademica().transformar(crudo, rep, ContextoTransformacion())
    assert len(tablas["fact_historial"]) == 1
    assert tablas["fact_historial"][0]["codigo_asignatura"] == "IS-101"
    resumen = {f["fuente"]: f for f in rep.resumen()}["api-academica"]
    assert resumen["descartados"] == 3 and resumen["duplicados"] == 1 and resumen["fuera_de_rango"] == 1


def test_adaptador_mercado_sigue_la_paginacion():
    reset_cache()
    cliente = TestClient(create_mock_app())
    ofertas = AdaptadorMercadoLaboral().extraer(cliente)
    total = json.loads((ROOT / "data" / "sources" / "api-mercado-laboral.json").read_text(encoding="utf-8"))["ofertas"]
    assert len(ofertas) == len(total)


def test_fabrica_pone_la_taxonomia_primero():
    assert FabricaAdaptadores.crear_todos()[0].nombre == "taxonomia-competencias"


@pytest.fixture(scope="module")
def almacen(tmp_path_factory) -> Path:
    reset_cache()
    ruta = tmp_path_factory.mktemp("wh") / "kairo.db"
    ctx = ContextoPipeline(cliente=TestClient(create_mock_app()), ruta_almacen=ruta)
    Pipeline(pasos_estandar()).ejecutar(ctx)
    return ruta


def test_pipeline_completo_crea_el_modelo_dimensional(almacen):
    with sqlite3.connect(almacen) as con:
        tablas = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        assert {"dim_estudiante", "dim_competencia", "dim_perfil", "dim_actividad", "fact_historial", "fact_afinidad",
                "fact_recomendacion", "fact_requerimiento_perfil", "calidad_fuente", "linaje"} <= tablas
        assert con.execute("SELECT COUNT(*) FROM dim_estudiante").fetchone()[0] == 200
        # sin duplicados ni notas fuera de rango después de limpiar
        assert con.execute("SELECT COUNT(*) FROM (SELECT id_estudiante, codigo_asignatura FROM fact_historial GROUP BY 1, 2 HAVING COUNT(*) > 1)").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM fact_historial WHERE nota < 0 OR nota > 5").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM fact_historial WHERE codigo_asignatura NOT LIKE 'IS-%'").fetchone()[0] == 0
        # cada perfil tiene requisitos derivados del mercado
        assert con.execute("SELECT COUNT(DISTINCT perfil) FROM fact_requerimiento_perfil WHERE requerido > 0").fetchone()[0] == 4


def test_reporte_de_calidad_detecta_los_problemas_sembrados(almacen):
    with sqlite3.connect(almacen) as con:
        cal = {r[0]: r for r in con.execute("SELECT fuente, descartados, duplicados, fuera_de_rango, corregidos, imputados, no_mapeados FROM calidad_fuente")}
    assert cal["api-academica"][2] > 0 and cal["api-academica"][3] > 0  # duplicados y fuera de rango
    assert cal["api-encuestas"][5] > 0  # campos vacíos imputados
    assert cal["api-oferta-formativa"][4] > 0  # duraciones convertidas
    assert cal["api-mercado-laboral"][4] > 0  # habilidades normalizadas
    assert cal["api-eventos"][4] > 0  # fechas corregidas


def test_ninguna_actividad_completada_es_futura(almacen):
    with sqlite3.connect(almacen) as con:
        futuras = con.execute("""SELECT COUNT(*) FROM fact_actividad_completada f JOIN dim_actividad a USING (id_actividad)
                                 WHERE a.fecha IS NOT NULL AND a.fecha >= '2026-12-13'""").fetchone()[0]
    assert futuras == 0


def test_generador_reproducible(tmp_path):
    """Misma semilla ⇒ mismos archivos (se compara contra los versionados en data/sources)."""
    generador = runpy.run_path(str(ROOT / "scripts" / "generate_data.py"), run_name="kairo_generador")
    generador["main"](42, tmp_path)
    for archivo in (ROOT / "data" / "sources").glob("*.json"):
        assert (tmp_path / archivo.name).read_bytes() == archivo.read_bytes(), archivo.name


def test_periodos_coherentes():
    datos = json.loads((ROOT / "data" / "sources" / "api-academica.json").read_text(encoding="utf-8"))
    sem = {a["codigo"]: a["semestre"] for a in datos["asignaturas"]}
    periodos: dict[tuple[str, str], set[int]] = {}
    for h in datos["historial"]:
        codigo = nz.normalizar_codigo_asignatura(h["codigo_asignatura"])
        periodos.setdefault((h["id_estudiante"], h["periodo"]), set()).add(sem[codigo])
    assert all(len(s) == 1 for s in periodos.values())  # un solo semestre del pensum por periodo

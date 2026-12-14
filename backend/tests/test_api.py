"""API por rol: contratos, privacidad y errores."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from kairo.api import dependencias as dep
from kairo.api.main import crear_app
from kairo.engine.motor import MotorKairo
from kairo.repositories.repositorio import RepositorioSQLite
from kairo.services import servicios as s


@pytest.fixture(scope="module")
def cliente(tmp_path_factory):
    from kairo.pipeline.pasos import ContextoPipeline, Pipeline, pasos_estandar
    from kairo_mock.app import create_mock_app, reset_cache

    reset_cache()
    ruta = tmp_path_factory.mktemp("api") / "kairo.db"
    Pipeline(pasos_estandar()).ejecutar(ContextoPipeline(cliente=TestClient(create_mock_app()), ruta_almacen=ruta))
    repo = RepositorioSQLite(ruta)
    motor = MotorKairo(repo.catalogo())
    app = crear_app(con_frontend=False)
    for fabrica, clase in [(dep.servicio_estudiante, s.ServicioEstudiante), (dep.servicio_director, s.ServicioDirector),
                           (dep.servicio_empresas, s.ServicioEmpresas), (dep.servicio_academias, s.ServicioAcademias),
                           (dep.servicio_expertos, s.ServicioExpertos), (dep.servicio_admin, s.ServicioAdmin)]:
        app.dependency_overrides[fabrica] = lambda clase=clase: clase(repo, motor)
    return TestClient(app)


def test_salud(cliente):
    assert cliente.get("/api/salud").json()["estado"] == "ok"


def test_lista_y_ruta_de_estudiante(cliente):
    lista = cliente.get("/api/estudiantes").json()
    assert len(lista) == 200
    ruta = cliente.get(f"/api/estudiantes/{lista[0]['id']}/ruta").json()
    assert {"progreso", "competencias", "afinidades", "objetivo", "recomendaciones", "plan", "transferencia"} <= ruta.keys()
    assert len(ruta["competencias"]) == 12


def test_simulador_de_horas_valida_el_rango(cliente):
    assert cliente.get("/api/estudiantes/EST-0001/ruta?horas=12").json()["estudiante"]["horas_disponibles"] == 12
    assert cliente.get("/api/estudiantes/EST-0001/ruta?horas=-1").status_code == 422


def test_estudiante_inexistente(cliente):
    assert cliente.get("/api/estudiantes/NO-EXISTE/ruta").status_code == 404


def test_empresas_solo_ven_consentimiento_y_nunca_notas(cliente):
    datos = cliente.get("/api/empresas/resumen").json()
    assert datos["talento"]
    assert len(datos["talento"]) == datos["privacidad"]["con_consentimiento"]
    texto = str(datos["talento"]).lower()
    assert "nota" not in texto and "promedio" not in texto
    from kairo.services.servicios import ServicioEmpresas
    for t in datos["talento"]:
        assert set(t) <= ServicioEmpresas.CAMPOS_PERMITIDOS  # minimización: nada fuera de lo autorizado


def test_empresas_conservan_niveles_parciales(cliente):
    talento = cliente.get("/api/empresas/resumen").json()["talento"]
    assert any(0 < n < 1 for t in talento for n in t["competencias"].values())


@pytest.mark.parametrize("rol", ["director", "academias", "expertos", "admin"])
def test_resumenes_por_rol(cliente, rol):
    assert cliente.get(f"/api/{rol}/resumen").status_code == 200


def test_director_tiene_las_metricas_minimas(cliente):
    d = cliente.get("/api/director/resumen").json()
    for clave in ("cobertura_pensum", "brechas", "intereses", "disponibilidad", "demanda_oferta", "mercado_vs_programa", "apoyo"):
        assert d[clave], clave


def test_fuentes_simuladas_montadas(cliente):
    assert cliente.get("/mock/api-eventos/eventos").status_code == 200
    assert "next" in cliente.get("/mock/api-mercado-laboral/ofertas").json()


def test_openapi_documentado(cliente):
    esquema = cliente.get("/openapi.json").json()
    assert "/api/estudiantes/{id_estudiante}/ruta" in esquema["paths"]


def test_frontend_sin_cache_y_sin_salir_de_dist(tmp_path, monkeypatch):
    """index.html se revalida en cada visita (evita ver una versión vieja en la demo) y no se sirven archivos fuera de dist."""
    from fastapi.testclient import TestClient

    from kairo import config

    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<html>kairo</html>", encoding="utf-8")
    (tmp_path / "secreto.txt").write_text("SECRETO", encoding="utf-8")  # existe, pero fuera de dist
    monkeypatch.setattr(config, "FRONTEND_DIST", dist)
    c = TestClient(crear_app(con_mock=False, con_frontend=True))
    r = c.get("/estudiante/EST-0001")
    assert r.status_code == 200 and r.text == "<html>kairo</html>"
    assert r.headers["cache-control"] == "no-cache"
    r = c.get("/..%2Fsecreto.txt")  # intento de salir de dist
    assert "SECRETO" not in r.text and r.text == "<html>kairo</html>"


def test_competencias_y_perfiles_enlazados_con_esco(cliente):
    """ADR-0008: cada competencia y cada perfil tiene al menos un concepto ESCO con URI oficial."""
    admin = cliente.get("/api/admin/resumen").json()
    esco = admin["esco"]
    assert set(esco["competencias"]) == set(admin["competencias"]) and len(esco["competencias"]) == 12
    assert set(esco["perfiles"]) == set(admin["perfiles"]) and len(esco["perfiles"]) == 4
    for conceptos in esco["competencias"].values():
        assert conceptos and all(c["uri"].startswith("http://data.europa.eu/esco/skill/") and c["etiqueta"] for c in conceptos)
    for conceptos in esco["perfiles"].values():
        # El código de ocupación ESCO empieza por el grupo ISCO-08 de 4 dígitos (por ejemplo, 2511.4).
        assert conceptos and all(c["uri"].startswith("http://data.europa.eu/esco/occupation/") and c["codigo"][:4].isdigit() for c in conceptos)
    ruta = cliente.get("/api/estudiantes/EST-0010/ruta").json()
    assert set(ruta["esco_perfiles"]) == set(esco["perfiles"])

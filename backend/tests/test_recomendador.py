"""Motor de recomendación: ajustes, estrategias y casos borde que pide CLAUDE.md (A5.4)."""

from __future__ import annotations

from datetime import date

import pytest

from kairo.domain import reglas
from kairo.engine.estrategias import EstrategiaConsolidacion, EstrategiaExploracion, estrategia_para
from kairo.engine.motor import MotorKairo
from kairo.engine.recomendador import Recomendador, ajuste_carga, ajuste_modalidad
from tests.conftest import actividad, estudiante


def recomendar(catalogo, est, objetivo="A", etapa="consolidacion"):
    motor = MotorKairo(catalogo)
    niveles = motor.niveles(est)
    rec = Recomendador(estrategia_para(etapa), {c: x.nombre for c, x in catalogo.competencias.items()},
                       {p: x.nombre for p, x in catalogo.perfiles.items()}, catalogo.fecha_corte)
    return rec.recomendar(est, niveles, catalogo.perfiles, catalogo.actividades, objetivo)


def test_puntaje_es_el_producto_de_los_factores(catalogo):
    est = estudiante()  # X=1,5 ; Y=0,5 ; afinidad A = 2/4 = 0,5
    recs = {r.id_actividad: r for r in recomendar(catalogo, est)}
    cert = recs["CERT-Y"]
    # cierre: Y 0,5 → 1,25 ⇒ afinidad 0,5 → 0,6875 ; Δ = 0,1875
    assert cert.cierre == pytest.approx(0.1875)
    assert cert.ajuste_etapa == reglas.AJUSTE_ETAPA["consolidacion"]["certificacion"]
    assert cert.puntaje == pytest.approx(0.1875 * 1.3 * 1.0 * 1.0 * 100)


def test_consolidacion_excluye_lo_que_no_cierra_brecha(catalogo):
    ids = {r.id_actividad for r in recomendar(catalogo, estudiante())}
    assert "CURSO-Z" not in ids  # Z no la pide el perfil A
    assert {"CERT-Y", "CURSO-X"} <= ids


def test_no_recomienda_lo_completado_ni_eventos_pasados(catalogo):
    ids = {r.id_actividad for r in recomendar(catalogo, estudiante(hechas=("CERT-Y",)))}
    assert "CERT-Y" not in ids
    assert "CHARLA-PASADA" not in ids


def test_quien_trabaja_penaliza_presencial_con_horario_fijo():
    presencial = actividad("P", "curso", {"X": 1}, modalidad="presencial", horario_fijo=True)
    virtual = actividad("V", "curso", {"X": 1})
    f_p, razon = ajuste_modalidad(estudiante(trabaja=True), presencial)
    assert f_p == pytest.approx(0.6 * 0.85)
    assert "trabajas" in razon
    assert ajuste_modalidad(estudiante(trabaja=True), virtual)[0] == 1.0
    assert ajuste_modalidad(estudiante(trabaja=False), presencial)[0] == 1.0


def test_hogar_penaliza_horario_fijo():
    fijo = actividad("F", "curso", {"X": 1}, horario_fijo=True)
    assert ajuste_modalidad(estudiante(hogar=True), fijo)[0] == pytest.approx(0.9)


@pytest.mark.parametrize(("horas", "pide", "factor", "excede"), [(10, 5, 1.0, False), (5, 10, 0.5, True), (1, 10, 0.3, True), (0, 2, 0.3, True)])
def test_ajuste_de_carga(horas, pide, factor, excede):
    f, e = ajuste_carga(estudiante(horas=horas), actividad("A", "curso", {"X": 1}, horas_semana=pide))
    assert f == pytest.approx(factor)
    assert e is excede


def test_lo_que_no_cabe_va_al_intersemestral(catalogo):
    recs = {r.id_actividad: r for r in recomendar(catalogo, estudiante(horas=6))}
    assert recs["DIPLO-Y"].periodo == "intersemestral"  # pide 12 h/semana
    assert any("intersemestral" in t for t in recs["DIPLO-Y"].razones)


def test_el_plan_no_supera_las_horas_disponibles(catalogo):
    est = estudiante(horas=6)
    ruta = MotorKairo(catalogo).ruta(est)
    assert ruta["plan"]["horas_plan"] <= 6


def test_estudiante_sin_horas_todo_es_intersemestral(catalogo):
    ruta = MotorKairo(catalogo).ruta(estudiante(horas=0))
    assert ruta["plan"]["este_semestre"] == []
    assert all(r["periodo"] == "intersemestral" for r in ruta["recomendaciones"])


def test_exploracion_solo_actividades_cortas_y_con_expertos(catalogo):
    est = estudiante(semestre=2, interes=None, aprobadas=("S1",))
    recs = recomendar(catalogo, est, objetivo=None, etapa="exploracion")
    ids = {r.id_actividad for r in recs}
    assert "DIPLO-Y" not in ids and "CERT-Y" not in ids  # largos: no son para explorar
    assert "CHARLA-Z" in ids  # cupo reservado para encuentros con expertos


def test_exploracion_promedia_todos_los_perfiles(catalogo):
    est = estudiante(semestre=2, interes=None, aprobadas=())
    cierre, mejor, _, _ = EstrategiaExploracion().cierre_de_brecha({}, catalogo.actividades["CURSO-Z"], catalogo.perfiles, None)
    # Z=0,5 sube B de 0 a 0,25 y no cambia A ⇒ promedio (0 + 0,25) / 2
    assert cierre == pytest.approx(0.125)
    assert mejor == "B"
    assert est.semestre == 2


def test_exploracion_diversifica(catalogo):
    # dos cursos casi iguales para el perfil B: el segundo pierde 25 % frente a uno de otro perfil
    acts = dict(catalogo.actividades)
    acts["CURSO-Z2"] = actividad("CURSO-Z2", "curso", {"Z": 0.5}, horas_semana=4, horas_totales=24)
    from dataclasses import replace
    cat = replace(catalogo, actividades=acts)
    recs = recomendar(cat, estudiante(semestre=2, interes=None, aprobadas=()), objetivo=None, etapa="exploracion")
    penalizadas = [r for r in recs if r.ajuste_diversidad < 1]
    assert penalizadas and all(r.perfil_beneficiado == "B" for r in penalizadas)


def test_consolidacion_sin_interes_infiere_el_perfil_mas_afin(catalogo):
    est = estudiante(semestre=7, interes=None, aprobadas=("S3",))  # solo Z ⇒ más afín a B
    ruta = MotorKairo(catalogo).ruta(est)
    assert ruta["objetivo"]["perfil"] == "B"
    assert ruta["objetivo"]["inferido"] is True


def test_exploracion_sin_interes_no_fuerza_perfil(catalogo):
    ruta = MotorKairo(catalogo).ruta(estudiante(semestre=1, interes=None, aprobadas=()))
    assert ruta["objetivo"]["perfil"] is None
    assert ruta["recomendaciones"]  # aun así recibe sugerencias para explorar


def test_ultimo_semestre_tiene_perfil_profesional_sin_notas(catalogo):
    ruta = MotorKairo(catalogo).ruta(estudiante(semestre=10, hechas=("CERT-Y",)))
    perfil = ruta["perfil_profesional"]
    assert perfil is not None
    assert "Actividad CERT-Y" in perfil["certificaciones"]
    assert "nota" not in str(perfil).lower().replace("nunca notas", "")


def test_cambio_de_interes_transfiere_lo_ganado(catalogo):
    est = estudiante(interes="B", anterior="A", aprobadas=("S1", "S2"))
    ruta = MotorKairo(catalogo).ruta(est)
    hacia_a = next(t for t in ruta["transferencia"] if t["perfil"] == "A")
    assert hacia_a["afinidad"] == pytest.approx(0.5)
    assert {t["competencia"] for t in hacia_a["transferibles"]} == {"X", "Y"}
    assert hacia_a["es_anterior"] is True


def test_simulador_de_horas(catalogo):
    motor = MotorKairo(catalogo)
    pocas = motor.ruta(estudiante(horas=2))
    muchas = motor.ruta(estudiante(horas=2), horas_disponibles=20)
    assert muchas["estudiante"]["horas_disponibles"] == 20
    assert len(muchas["plan"]["este_semestre"]) >= len(pocas["plan"]["este_semestre"])


def test_coincidencia_con_ofertas(catalogo):
    ruta = MotorKairo(catalogo).ruta(estudiante())
    of = {o["id_oferta"]: o for o in ruta["ofertas_compatibles"]}
    assert of["O2"]["coincidencia"] == pytest.approx(0.75)  # X=1,5 de 2
    assert of["O1"]["coincidencia"] == pytest.approx(0.5)


def test_cada_recomendacion_explica_por_que(catalogo):
    for r in recomendar(catalogo, estudiante()):
        assert r.razones and r.razones[0].startswith("Te sugerimos")


def test_resultado_determinista(catalogo):
    motor = MotorKairo(catalogo)
    assert motor.ruta(estudiante()) == motor.ruta(estudiante())


def test_fabrica_de_estrategias():
    assert isinstance(estrategia_para("exploracion"), EstrategiaExploracion)
    assert isinstance(estrategia_para("consolidacion"), EstrategiaConsolidacion)
    with pytest.raises(KeyError):
        estrategia_para("otra")


def test_fecha_corte_filtra_eventos(catalogo):
    rec = Recomendador(EstrategiaConsolidacion(), {}, {}, date(2028, 1, 1))
    assert "CHARLA-Z" not in {a.id for a in rec.candidatas(estudiante(), catalogo.actividades)}


def test_eventos_con_fecha_fija_no_se_aplazan(catalogo):
    """Un evento fechado no tiene otra edición: nunca va al intersemestral ni al siguiente semestre."""
    for horas in (0, 1, 2, 3):
        est = estudiante(semestre=3, interes=None, horas=horas)
        for r in recomendar(catalogo, est, objetivo=None, etapa="exploracion"):
            if r.fecha is not None:
                assert r.periodo == "este_semestre", (horas, r.id_actividad, r.periodo)

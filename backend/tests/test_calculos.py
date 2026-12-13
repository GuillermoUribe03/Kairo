"""Fórmulas base con resultados conocidos (calculados a mano en docs/07-logica-y-criterios.md)."""

from __future__ import annotations

import pytest

from kairo.domain.models import OfertaLaboral
from kairo.engine.calculos import afinidad, brecha, calcular_niveles, derivar_requisitos, etapa_de, redondear_medio, sumar_aportes
from tests.conftest import estudiante


def test_nivel_suma_asignaturas_y_actividades(catalogo):
    est = estudiante(aprobadas=("S1", "S2"), hechas=("CURSO-X",))
    niveles, evidencias = calcular_niveles(est, catalogo.asignaturas, catalogo.actividades)
    assert niveles == {"X": 2.0, "Y": 0.5}  # X: 1 + 0,5 + 0,5 ; Y: 0,5
    assert {e.id for e in evidencias if e.competencia == "X"} == {"S1", "S2", "CURSO-X"}


def test_nivel_tiene_tope_en_3(catalogo):
    est = estudiante(aprobadas=("S1", "S2"), hechas=())
    niveles, _ = calcular_niveles(est, catalogo.asignaturas, catalogo.actividades)
    assert sumar_aportes(niveles, {"X": 5.0})["X"] == 3.0


def test_ignora_codigos_desconocidos(catalogo):
    est = estudiante(aprobadas=("NO-EXISTE",), hechas=("TAMPOCO",))
    assert calcular_niveles(est, catalogo.asignaturas, catalogo.actividades)[0] == {}


def test_afinidad_ejemplo_a_mano():
    # requerido X=2, Y=2 (Σ=4); nivel X=2, Y=0,5 → (2 + 0,5) / 4 = 0,625
    assert afinidad({"X": 2.0, "Y": 0.5}, {"X": 2.0, "Y": 2.0}) == pytest.approx(0.625)


def test_afinidad_no_premia_exceso():
    # tener X=3 cuando se piden 2 no compensa la Y que falta
    assert afinidad({"X": 3.0}, {"X": 2.0, "Y": 2.0}) == pytest.approx(0.5)


def test_afinidad_perfil_sin_requisitos():
    assert afinidad({"X": 3.0}, {}) == 0.0


def test_brecha_solo_positiva():
    assert brecha({"X": 2.5, "Y": 0.5}, {"X": 2.0, "Y": 2.0}) == {"Y": 1.5}


@pytest.mark.parametrize(("x", "esperado"), [(0.0, 0.0), (0.2, 0.0), (0.25, 0.5), (0.74, 0.5), (0.75, 1.0), (1.2, 1.0), (2.7, 2.5), (2.75, 3.0), (3.0, 3.0)])
def test_redondeo_a_medio(x, esperado):
    assert redondear_medio(x) == esperado


def test_requisitos_derivados_de_la_frecuencia():
    ofertas = [OfertaLaboral(f"O{i}", "c", "e", "junior", "m", "A", {"X": 2.0, **({"Y": 2.0} if i < 2 else {}), **({"Z": 2.0} if i == 0 else {})})
               for i in range(10)]
    req = derivar_requisitos(ofertas, ["A", "B"])["A"]
    assert req.n_ofertas == 10
    assert req.frecuencias == {"X": 1.0, "Y": 0.2, "Z": 0.1}
    # X: 3 × 1,0 = 3 ; Y: 3 × 0,2 = 0,6 → 0,5 ; Z: 0,1 < umbral 0,15 → no se exige
    assert req.requeridos == {"X": 3.0, "Y": 0.5}


def test_perfil_sin_ofertas_no_exige_nada():
    assert derivar_requisitos([], ["B"])["B"].requeridos == {}


@pytest.mark.parametrize(("semestre", "etapa"), [(1, "exploracion"), (4, "exploracion"), (5, "consolidacion"), (10, "consolidacion")])
def test_etapa_por_semestre(semestre, etapa):
    assert etapa_de(estudiante(semestre=semestre)) == etapa


def test_requisito_usa_la_frecuencia_exacta():
    """7 de 12 ofertas: 3 × 0,58333 = 1,75 → 2 (con 0,583 redondeado daría 1,749 → 1,5)."""
    ofertas = [OfertaLaboral(id=f"O{i}", cargo="c", empresa="e", nivel="junior", ciudad="x", perfil="P",
                             requeridos={"A": 2.0} if i < 7 else {"B": 2.0}) for i in range(12)]
    assert derivar_requisitos(ofertas, ["P"])["P"].requeridos["A"] == 2.0

"""Recomendador: aplica la estrategia de la etapa, los ajustes de modalidad y carga,
arma un plan que cabe en las horas del estudiante y explica cada sugerencia."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date

from kairo.domain import reglas
from kairo.domain.models import Actividad, Estudiante, Perfil
from kairo.engine.estrategias import EstrategiaRecomendacion

ETIQUETA_TIPO = {"charla": "esta charla", "mentoria": "esta mentoría", "curso": "este curso", "reto": "este reto", "certificacion": "esta certificación", "diplomado": "este diplomado"}


@dataclass
class Recomendacion:
    id_actividad: str
    nombre: str
    tipo: str
    proveedor: str
    modalidad: str
    horario_fijo: bool
    horas_semana: float
    semanas: float
    costo_cop: int
    fecha: str | None
    puntaje: float
    cierre: float
    ajuste_etapa: float
    ajuste_modalidad: float
    ajuste_carga: float
    ajuste_diversidad: float
    perfil_beneficiado: str
    afinidad_antes: float
    afinidad_despues: float
    sube: list[dict] = field(default_factory=list)
    periodo: str = "este_semestre"
    """este_semestre | siguiente_semestre | intersemestral"""
    razones: list[str] = field(default_factory=list)


def ajuste_modalidad(estudiante: Estudiante, actividad: Actividad) -> tuple[float, str | None]:
    """Quien trabaja o tiene hogar a cargo necesita flexibilidad: se penaliza lo presencial y el horario fijo."""
    factor, razon = 1.0, None
    if estudiante.trabaja:
        factor = reglas.AJUSTE_MODALIDAD_TRABAJA.get(actividad.modalidad, 1.0)
        if actividad.horario_fijo:
            factor *= reglas.PENALIZACION_HORARIO_FIJO
        if factor < 1:
            razon = f"Baja en la lista porque trabajas y es {actividad.modalidad}{' con horario fijo' if actividad.horario_fijo else ''}."
        elif actividad.modalidad == "virtual" and not actividad.horario_fijo:
            razon = "Es virtual y a tu ritmo: compatible con tu trabajo."
    if estudiante.hogar and actividad.horario_fijo:
        factor *= reglas.PENALIZACION_HOGAR_HORARIO_FIJO
        razon = (razon or "") + " Tiene horario fijo y reportaste responsabilidades de hogar."
    return factor, (razon.strip() if razon else None)


def ajuste_carga(estudiante: Estudiante, actividad: Actividad) -> tuple[float, bool]:
    """Si pide más horas semanales de las disponibles, baja (con piso) y va al intersemestral."""
    disponibles = estudiante.horas_disponibles
    if actividad.horas_semana <= disponibles:
        return 1.0, False
    if disponibles <= 0:
        return reglas.PISO_AJUSTE_CARGA, True
    return max(reglas.PISO_AJUSTE_CARGA, disponibles / actividad.horas_semana), True


class Recomendador:
    def __init__(self, estrategia: EstrategiaRecomendacion, nombres_competencias: Mapping[str, str], nombres_perfiles: Mapping[str, str], fecha_corte: date):
        self.estrategia = estrategia
        self.nombres_comp = nombres_competencias
        self.nombres_perfil = nombres_perfiles
        self.fecha_corte = fecha_corte

    def candidatas(self, estudiante: Estudiante, actividades: Mapping[str, Actividad]) -> list[Actividad]:
        """Excluye lo ya completado y los eventos que ya ocurrieron."""
        hechas = set(estudiante.actividades_completadas)
        return [a for a in actividades.values()
                if a.id not in hechas and (a.fecha is None or date.fromisoformat(a.fecha) >= self.fecha_corte) and self.estrategia.admite(a)]

    def recomendar(
        self,
        estudiante: Estudiante,
        niveles: Mapping[str, float],
        perfiles: Mapping[str, Perfil],
        actividades: Mapping[str, Actividad],
        objetivo: str | None,
        n: int = reglas.N_RECOMENDACIONES,
    ) -> list[Recomendacion]:
        evaluadas: list[Recomendacion] = []
        for act in self.candidatas(estudiante, actividades):
            cierre, beneficiado, antes, despues = self.estrategia.cierre_de_brecha(niveles, act, perfiles, objetivo)
            if cierre <= 1e-9:
                continue  # no aporta nada a lo que el estudiante necesita
            etapa = self.estrategia.ajuste_etapa(act)
            modalidad, razon_mod = ajuste_modalidad(estudiante, act)
            carga, excede = ajuste_carga(estudiante, act)
            if excede and act.fecha is not None:
                continue  # un evento con fecha fija no se puede aplazar: si no cabe, no se recomienda
            rec = Recomendacion(
                id_actividad=act.id, nombre=act.nombre, tipo=act.tipo, proveedor=act.proveedor, modalidad=act.modalidad,
                horario_fijo=act.horario_fijo, horas_semana=act.horas_semana, semanas=act.semanas, costo_cop=act.costo_cop, fecha=act.fecha,
                puntaje=cierre * etapa * modalidad * carga * 100, cierre=cierre, ajuste_etapa=etapa, ajuste_modalidad=modalidad,
                ajuste_carga=carga, ajuste_diversidad=1.0, perfil_beneficiado=beneficiado, afinidad_antes=antes, afinidad_despues=despues,
                sube=[{"competencia": c, "nombre": self.nombres_comp.get(c, c), "de": round(niveles.get(c, 0.0), 2),
                       "a": round(min(reglas.NIVEL_MAXIMO, niveles.get(c, 0.0) + v), 2)} for c, v in act.aportes.items()
                      if niveles.get(c, 0.0) < reglas.NIVEL_MAXIMO],
                periodo="intersemestral" if excede else "este_semestre",
            )
            rec.razones = self._razones(estudiante, rec, razon_mod, excede)
            evaluadas.append(rec)
        evaluadas.sort(key=lambda r: (-r.puntaje, r.id_actividad))
        reservadas: list[Recomendacion] = []
        if self.estrategia.cupos_expertos:
            expertos = [r for r in evaluadas if r.tipo in reglas.TIPOS_EXPERTOS]
            reservadas = self._diversificar(expertos, self.estrategia.cupos_expertos)
            for r in reservadas:
                r.razones.insert(1, "Es un encuentro con una persona de la industria: la mejor forma de descubrir si un perfil te gusta.")
            evaluadas = [r for r in evaluadas if r not in reservadas]
        if self.estrategia.diversificar:
            elegidas = self._diversificar(evaluadas, n - len(reservadas), previas=reservadas)
        else:
            elegidas = evaluadas[: n - len(reservadas)]
        finales = self._planificar(estudiante, reservadas + elegidas)
        return sorted(finales, key=lambda r: (-r.puntaje, r.id_actividad))

    def _diversificar(self, ordenadas: list[Recomendacion], n: int, previas: list[Recomendacion] | None = None) -> list[Recomendacion]:
        """Selección voraz: cada actividad extra que favorece al mismo perfil pierde 25 %."""
        restantes = list(ordenadas)
        elegidas: list[Recomendacion] = []
        conteo: dict[str, int] = {}
        for r in previas or []:
            conteo[r.perfil_beneficiado] = conteo.get(r.perfil_beneficiado, 0) + 1
        while restantes and len(elegidas) < n:
            def ajustado(r: Recomendacion) -> float:
                return r.puntaje * reglas.FACTOR_DIVERSIDAD ** conteo.get(r.perfil_beneficiado, 0)
            mejor = max(restantes, key=lambda r: (ajustado(r), r.id_actividad))
            factor = reglas.FACTOR_DIVERSIDAD ** conteo.get(mejor.perfil_beneficiado, 0)
            if factor < 1:
                mejor.ajuste_diversidad = factor
                mejor.puntaje *= factor
            elif mejor.perfil_beneficiado not in conteo and (elegidas or previas):
                mejor.razones.append(f"Suma variedad: te acerca a {self.nombres_perfil.get(mejor.perfil_beneficiado)}, un perfil distinto a las otras sugerencias.")
            conteo[mejor.perfil_beneficiado] = conteo.get(mejor.perfil_beneficiado, 0) + 1
            elegidas.append(mejor)
            restantes.remove(mejor)
        return elegidas

    def _planificar(self, estudiante: Estudiante, recs: list[Recomendacion]) -> list[Recomendacion]:
        """Arma un plan que cabe en las horas semanales.

        Primero entran los eventos con fecha fija (no habrá otra edición); si uno ya no cabe, se descarta.
        Después, las actividades flexibles: las que no caben pasan al siguiente semestre.
        """
        libres = estudiante.horas_disponibles
        finales: list[Recomendacion] = []
        for r in sorted(recs, key=lambda r: r.fecha is None):  # estable: fechadas primero, mismo orden relativo
            if r.periodo == "intersemestral":
                finales.append(r)
            elif r.horas_semana <= libres:
                libres -= r.horas_semana
                finales.append(r)
            elif r.fecha is None:
                r.periodo = "siguiente_semestre"
                finales.append(r)
        return finales

    def _razones(self, est: Estudiante, r: Recomendacion, razon_mod: str | None, excede: bool) -> list[str]:
        razones = []
        perfil = self.nombres_perfil.get(r.perfil_beneficiado, r.perfil_beneficiado)
        subidas = ", ".join(f"{s['nombre']} ({s['de']:g} → {s['a']:g})" for s in r.sube)
        if self.estrategia.etapa == "exploracion":
            razones.append(f"Te sugerimos {ETIQUETA_TIPO.get(r.tipo, r.tipo)} porque amplía tu base en {subidas}; la que más se beneficia es la ruta de {perfil}.")
        else:
            razones.append(
                f"Te sugerimos {ETIQUETA_TIPO.get(r.tipo, r.tipo)} porque sube tu afinidad con {perfil} de {r.afinidad_antes:.0%} a {r.afinidad_despues:.0%}: fortalece {subidas}.")
        if r.ajuste_etapa > 1:
            razones.append(f"En tu etapa ({'exploración' if self.estrategia.etapa == 'exploracion' else 'consolidación'}) este tipo de actividad pesa más.")
        if razon_mod:
            razones.append(razon_mod)
        if excede:
            razones.append(f"Pide {r.horas_semana:g} h/semana y tienes {est.horas_disponibles:g}: mejor en el periodo intersemestral.")
        elif est.horas_imputadas:
            razones.append(f"No reportaste tus horas disponibles; supusimos {est.horas_disponibles:g} h/semana.")
        if r.costo_cop == 0:
            razones.append("No tiene costo.")
        return razones

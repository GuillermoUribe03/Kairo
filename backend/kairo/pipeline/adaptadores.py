"""Adaptadores de fuentes (patrón Adapter).

Cada adaptador sabe dos cosas de UNA fuente:
1. ``extraer``: cómo pedir sus datos (rutas, paginación, envoltorio de la respuesta).
2. ``transformar``: cómo traducir su formato al modelo interno, validando con pydantic
   y registrando cada corrección o descarte en el reporte de calidad.

Agregar una fuente nueva = escribir un adaptador nuevo y registrarlo en la fábrica,
sin tocar los existentes (principio abierto/cerrado).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from typing import Any, Protocol

from pydantic import BaseModel, ValidationError, field_validator

from kairo.domain import reglas
from kairo.pipeline import normalizadores as nz
from kairo.pipeline.calidad import ReporteCalidad

Tablas = dict[str, list[dict[str, Any]]]


class ClienteHTTP(Protocol):
    """Lo mínimo que un adaptador necesita de un cliente HTTP (httpx o TestClient)."""

    def get(self, url: str, params: dict | None = None) -> Any: ...


class ContextoTransformacion:
    """Información compartida entre adaptadores: la taxonomía de referencia y la fecha de corte."""

    def __init__(self) -> None:
        self.competencias: dict[str, str] = {}  # código → nombre
        self.sinonimos: dict[str, list[str]] = {}
        self.perfiles: dict[str, str] = {}
        self.fecha_corte: date = date(2026, 12, 13)
        self._por_nombre: dict[str, str] = {}

    def registrar_taxonomia(self, competencias: list[dict], perfiles: list[dict]) -> None:
        for c in competencias:
            self.competencias[c["codigo"]] = c["nombre"]
            self.sinonimos[c["codigo"]] = [c["nombre"], *c["sinonimos"]]
            self._por_nombre[nz.clave(c["nombre"])] = c["codigo"]
            self._por_nombre[nz.clave(c["codigo"])] = c["codigo"]
        self.perfiles = {p["codigo"]: p["nombre"] for p in perfiles}

    def competencia_por_nombre(self, nombre: str) -> str | None:
        k = nz.clave(nombre)
        if k in self._por_nombre:
            return self._por_nombre[k]
        codigo, _ = nz.NormalizadorHabilidades(self.sinonimos).mapear(nombre)
        return codigo


class AdaptadorFuente(ABC):
    nombre: str

    @abstractmethod
    def extraer(self, cliente: ClienteHTTP) -> Any:
        """Pide los datos crudos a la fuente."""

    @abstractmethod
    def transformar(self, crudo: Any, reporte: ReporteCalidad, ctx: ContextoTransformacion) -> Tablas:
        """Traduce el formato de la fuente al modelo interno."""

    def _get(self, cliente: ClienteHTTP, ruta: str, **params: Any) -> Any:
        resp = cliente.get(f"/{self.nombre}{ruta}", params=params or None)
        resp.raise_for_status()
        return resp.json()


# ---------------------------------------------------------------------------
class AdaptadorTaxonomia(AdaptadorFuente):
    nombre = "taxonomia-competencias"

    def extraer(self, cliente: ClienteHTTP) -> Any:
        return {"competencias": self._get(cliente, "/competencias")["competencias"], "perfiles": self._get(cliente, "/perfiles")}

    def transformar(self, crudo: Any, reporte: ReporteCalidad, ctx: ContextoTransformacion) -> Tablas:
        reporte.leido(self.nombre, len(crudo["competencias"]) + len(crudo["perfiles"]))
        ctx.registrar_taxonomia(crudo["competencias"], crudo["perfiles"])
        reporte.cargado(self.nombre, len(crudo["competencias"]) + len(crudo["perfiles"]))
        return {
            "dim_competencia": [{"codigo": c["codigo"], "nombre": c["nombre"], "descripcion": c["descripcion"]} for c in crudo["competencias"]],
            "dim_perfil": [{"codigo": p["codigo"], "nombre": p["nombre"]} for p in crudo["perfiles"]],
            # Enlace con ESCO (ADR-0008): referencia para el lenguaje común; el motor no lo usa para calcular.
            "dim_competencia_esco": [{"competencia": c["codigo"], "esco_uri": e["uri"], "esco_etiqueta": e["etiqueta"], "esco_tipo": e.get("tipo")}
                                     for c in crudo["competencias"] for e in c.get("esco", [])],
            "dim_perfil_esco": [{"perfil": p["codigo"], "esco_uri": e["uri"], "esco_etiqueta": e["etiqueta"], "codigo_esco": e.get("codigo_esco")}
                                for p in crudo["perfiles"] for e in p.get("esco", [])],
        }


# ---------------------------------------------------------------------------
class HistorialRaw(BaseModel):
    id_estudiante: str
    codigo_asignatura: str
    periodo: str
    nota: float | None
    estado: str


class AdaptadorAcademica(AdaptadorFuente):
    nombre = "api-academica"

    def extraer(self, cliente: ClienteHTTP) -> Any:
        historial: list[dict] = []
        pagina = 1
        while True:  # paginación por número de página
            resp = self._get(cliente, "/historial", pagina=pagina)
            historial.extend(resp["registros"])
            if pagina >= resp["total_paginas"]:
                break
            pagina += 1
        return {
            "asignaturas": self._get(cliente, "/asignaturas"),
            "estudiantes": self._get(cliente, "/estudiantes"),
            "historial": historial,
            "extension": self._get(cliente, "/extension"),
        }

    def transformar(self, crudo: Any, reporte: ReporteCalidad, ctx: ContextoTransformacion) -> Tablas:
        f = self.nombre
        asignaturas, aportes = [], []
        for a in crudo["asignaturas"]:
            reporte.leido(f)
            asignaturas.append({"codigo": a["codigo"], "nombre": a["nombre"], "semestre": a["semestre"], "creditos": a["creditos"]})
            for comp, valor in a.get("aportes_competencias", {}).items():
                aportes.append({"codigo_asignatura": a["codigo"], "competencia": comp, "aporte": float(valor)})
            reporte.cargado(f)
        codigos_validos = {a["codigo"] for a in asignaturas}

        estudiantes = []
        for e in crudo["estudiantes"]:
            reporte.leido(f)
            estudiantes.append({"id_estudiante": e["id_estudiante"], "programa": e["programa"], "semestre": int(e["semestre_actual"]), "periodo_ingreso": e["periodo_ingreso"]})
            reporte.cargado(f)

        historial: dict[tuple[str, str], dict] = {}
        for r in crudo["historial"]:
            reporte.leido(f)
            try:
                reg = HistorialRaw.model_validate(r)
            except ValidationError:
                reporte.registrar(f, "esquema inválido", "historial", "descartado", r)
                continue
            codigo = nz.normalizar_codigo_asignatura(reg.codigo_asignatura)
            if codigo != reg.codigo_asignatura:
                reporte.registrar(f, "código de asignatura con formato mixto", "codigo_asignatura", "corregido", f"{reg.codigo_asignatura} → {codigo}")
            if codigo not in codigos_validos:
                reporte.registrar(f, "asignatura inexistente en el pensum", "codigo_asignatura", "descartado", reg.codigo_asignatura)
                continue
            if reg.nota is not None and not 0.0 <= reg.nota <= 5.0:
                reporte.registrar(f, "nota fuera de rango [0, 5]", "nota", "descartado", reg.nota)
                continue
            llave = (reg.id_estudiante, codigo)
            if llave in historial:
                reporte.registrar(f, "registro duplicado", "historial", "descartado", f"{reg.id_estudiante} {codigo}")
                continue
            historial[llave] = {"id_estudiante": reg.id_estudiante, "codigo_asignatura": codigo, "periodo": reg.periodo, "nota": reg.nota, "estado": reg.estado.upper()}
            reporte.cargado(f)

        extension = []
        for x in crudo["extension"]:
            reporte.leido(f)
            extension.append({"id_estudiante": x["id_estudiante"], "id_actividad": x["id_actividad"]})
            reporte.cargado(f)

        return {
            "dim_asignatura": asignaturas,
            "puente_asignatura_competencia": aportes,
            "dim_estudiante_base": estudiantes,
            "fact_historial": list(historial.values()),
            "fact_actividad_completada": extension,
        }


# ---------------------------------------------------------------------------
class RespuestaEncuestaRaw(BaseModel):
    estudiante: str
    interes_profesional: str | None = None
    interes_anterior: str | None = None
    horas_semana_disponibles: str | None = None
    trabaja: str | bool | None = None
    responsabilidades_hogar: str | bool | None = None
    modalidad_preferida: str | None = None
    autoriza_compartir_con_empresas: bool = False


class AdaptadorEncuestas(AdaptadorFuente):
    nombre = "api-encuestas"
    HORAS_MAXIMAS = 60.0

    def extraer(self, cliente: ClienteHTTP) -> Any:
        return self._get(cliente, "/respuestas")["items"]

    def transformar(self, crudo: Any, reporte: ReporteCalidad, ctx: ContextoTransformacion) -> Tablas:
        f = self.nombre
        filas = []
        for r in crudo:
            reporte.leido(f)
            try:
                reg = RespuestaEncuestaRaw.model_validate(r)
            except ValidationError:
                reporte.registrar(f, "esquema inválido", "respuesta", "descartado", r)
                continue
            interes = nz.normalizar_interes(reg.interes_profesional)
            if reg.interes_profesional and interes is None:
                reporte.registrar(f, "interés sin perfil reconocible (texto libre)", "interes_profesional", "imputado", reg.interes_profesional)
            elif interes:
                reporte.registrar(f, "texto libre normalizado a perfil", "interes_profesional", "corregido", f"{reg.interes_profesional} → {interes}")
            horas = nz.normalizar_horas(reg.horas_semana_disponibles)
            imputadas = False
            if horas is None:
                reporte.registrar(f, "campo vacío: horas disponibles", "horas_semana_disponibles", "imputado", repr(reg.horas_semana_disponibles))
                horas, imputadas = reglas.HORAS_POR_DEFECTO, True
            elif horas > self.HORAS_MAXIMAS:
                reporte.registrar(f, "horas fuera de rango [0, 60]", "horas_semana_disponibles", "imputado", reg.horas_semana_disponibles)
                horas, imputadas = reglas.HORAS_POR_DEFECTO, True
            trabaja = nz.normalizar_si_no(reg.trabaja)
            if trabaja is None:
                reporte.registrar(f, "campo vacío: trabaja", "trabaja", "imputado", repr(reg.trabaja))
                trabaja = False
            modalidad = nz.normalizar_modalidad(reg.modalidad_preferida)
            if modalidad is None:
                reporte.registrar(f, "campo vacío: modalidad", "modalidad_preferida", "imputado", repr(reg.modalidad_preferida))
            elif modalidad != reg.modalidad_preferida:
                reporte.registrar(f, "modalidad sin normalizar", "modalidad_preferida", "corregido", f"{reg.modalidad_preferida!r} → {modalidad}")
            filas.append({
                "id_estudiante": reg.estudiante,
                "interes": interes,
                "interes_anterior": nz.normalizar_interes(reg.interes_anterior),
                "horas_disponibles": horas,
                "horas_imputadas": imputadas,
                "trabaja": trabaja,
                "hogar": bool(nz.normalizar_si_no(reg.responsabilidades_hogar)),
                "modalidad_preferida": modalidad,
                "consentimiento": reg.autoriza_compartir_con_empresas,
            })
            reporte.cargado(f)
        return {"encuesta": filas}


# ---------------------------------------------------------------------------
HORAS_SEMANA_DEFECTO_TIPO = {"curso": 4.0, "certificacion": 5.0, "diplomado": 8.0}


class ItemOfertaRaw(BaseModel):
    codigo: str
    titulo: str
    proveedor: str
    tipo_oferta: str
    duracion: str
    dedicacion_semanal_horas: float | None = None
    modalidad: str
    horario_fijo: bool = False
    costo_cop: int = 0
    competencias: list[str]

    @field_validator("tipo_oferta")
    @classmethod
    def tipo_valido(cls, v: str) -> str:
        v = nz.clave(v)
        if v not in reglas.APORTE_POR_TIPO:
            raise ValueError(f"tipo desconocido {v}")
        return v


def _aportes(nombres: list[str], tipo: str, ctx: ContextoTransformacion, reporte: ReporteCalidad, fuente: str, id_act: str) -> list[dict]:
    filas = []
    for nombre in nombres:
        comp = ctx.competencia_por_nombre(nombre)
        if comp is None:
            reporte.registrar(fuente, "competencia no reconocida en la taxonomía", "competencias", "no_mapeado", nombre)
            continue
        if nz.clave(nombre) != nz.clave(ctx.competencias[comp]):
            reporte.registrar(fuente, "nombre de competencia sin normalizar", "competencias", "corregido", f"{nombre} → {comp}")
        filas.append({"id_actividad": id_act, "competencia": comp, "aporte": reglas.APORTE_POR_TIPO[tipo]})
    return filas


class AdaptadorOfertaFormativa(AdaptadorFuente):
    nombre = "api-oferta-formativa"

    def extraer(self, cliente: ClienteHTTP) -> Any:
        return self._get(cliente, "/catalogo")["items"]

    def transformar(self, crudo: Any, reporte: ReporteCalidad, ctx: ContextoTransformacion) -> Tablas:
        f = self.nombre
        actividades, aportes = [], []
        for r in crudo:
            reporte.leido(f)
            try:
                it = ItemOfertaRaw.model_validate(r)
                horas, semanas, hsem, imputado = nz.normalizar_duracion(it.duracion, it.dedicacion_semanal_horas, HORAS_SEMANA_DEFECTO_TIPO.get(it.tipo_oferta, 4.0))
            except (ValidationError, ValueError) as err:
                reporte.registrar(f, "esquema o duración inválida", "item", "descartado", err)
                continue
            if not nz.clave(it.duracion).endswith(("horas", "h")):
                reporte.registrar(f, "duración en unidades distintas (semanas/meses)", "duracion", "corregido", f"{it.duracion} → {horas:.0f} h")
            if imputado:
                reporte.registrar(f, "campo vacío: dedicación semanal", "dedicacion_semanal_horas", "imputado", it.codigo)
            actividades.append({
                "id_actividad": it.codigo, "nombre": it.titulo, "proveedor": it.proveedor, "tipo": it.tipo_oferta,
                "origen": "oferta", "horas_totales": horas, "semanas": semanas, "horas_semana": hsem,
                "modalidad": nz.normalizar_modalidad(it.modalidad) or "virtual", "horario_fijo": it.horario_fijo,
                "costo_cop": it.costo_cop, "fecha": None, "cupos": None, "fuente": f,
            })
            aportes.extend(_aportes(it.competencias, it.tipo_oferta, ctx, reporte, f, it.codigo))
            reporte.cargado(f)
        return {"dim_actividad": actividades, "puente_actividad_competencia": aportes}


# ---------------------------------------------------------------------------
class EventoRaw(BaseModel):
    id: str
    tipo: str
    tema: str
    experto: str
    fecha: str
    cupos: int
    horas_totales: float
    semanas: float
    modalidad: str
    horario_fijo: bool = True
    competencias: list[str]


class AdaptadorEventos(AdaptadorFuente):
    nombre = "api-eventos"

    def extraer(self, cliente: ClienteHTTP) -> Any:
        return self._get(cliente, "/eventos")

    def transformar(self, crudo: Any, reporte: ReporteCalidad, ctx: ContextoTransformacion) -> Tablas:
        f = self.nombre
        actividades, aportes = [], []
        for r in crudo:
            reporte.leido(f)
            try:
                ev = EventoRaw.model_validate(r)
            except ValidationError as err:
                reporte.registrar(f, "esquema inválido", "evento", "descartado", err)
                continue
            fecha = nz.normalizar_fecha(ev.fecha)
            if fecha is None:
                reporte.registrar(f, "fecha no reconocible", "fecha", "descartado", ev.fecha)
                continue
            if fecha.isoformat() != ev.fecha:
                reporte.registrar(f, "fecha en formato distinto a ISO 8601", "fecha", "corregido", f"{ev.fecha} → {fecha.isoformat()}")
            tipo = nz.clave(ev.tipo)
            actividades.append({
                "id_actividad": ev.id, "nombre": ev.tema, "proveedor": ev.experto, "tipo": tipo, "origen": "evento",
                "horas_totales": ev.horas_totales, "semanas": ev.semanas, "horas_semana": round(ev.horas_totales / ev.semanas, 1),
                "modalidad": nz.normalizar_modalidad(ev.modalidad) or "virtual", "horario_fijo": ev.horario_fijo,
                "costo_cop": 0, "fecha": fecha.isoformat(), "cupos": ev.cupos, "fuente": f,
            })
            aportes.extend(_aportes(ev.competencias, tipo, ctx, reporte, f, ev.id))
            reporte.cargado(f)
        return {"dim_actividad": actividades, "puente_actividad_competencia": aportes}


# ---------------------------------------------------------------------------
class OfertaLaboralRaw(BaseModel):
    id_oferta: str
    cargo: str
    empresa: str
    nivel: str
    ciudad: str
    habilidades: str
    publicada: str


class AdaptadorMercadoLaboral(AdaptadorFuente):
    nombre = "api-mercado-laboral"

    def extraer(self, cliente: ClienteHTTP) -> Any:
        ofertas: list[dict] = []
        page: int | None = 1
        while page:  # paginación por cursor "next"
            resp = self._get(cliente, "/ofertas", page=page, size=50)
            ofertas.extend(resp["results"])
            page = resp["next"]
        return ofertas

    def transformar(self, crudo: Any, reporte: ReporteCalidad, ctx: ContextoTransformacion) -> Tablas:
        f = self.nombre
        normalizador = nz.NormalizadorHabilidades(ctx.sinonimos)
        ofertas, requisitos, vistos = [], [], set()
        for r in crudo:
            reporte.leido(f)
            try:
                of = OfertaLaboralRaw.model_validate(r)
            except ValidationError as err:
                reporte.registrar(f, "esquema inválido", "oferta", "descartado", err)
                continue
            if of.id_oferta in vistos:
                reporte.registrar(f, "registro duplicado", "id_oferta", "descartado", of.id_oferta)
                continue
            vistos.add(of.id_oferta)
            perfil = nz.perfil_de_cargo(of.cargo)
            if perfil is None:
                reporte.registrar(f, "cargo sin perfil reconocible", "cargo", "no_mapeado", of.cargo)
            nivel = reglas.NIVEL_POR_SENIORITY.get(nz.clave(of.nivel), 2.0)
            comps: dict[str, list[str]] = {}
            for hab in [h.strip() for h in of.habilidades.split(",") if h.strip()]:
                comp, metodo = normalizador.mapear(hab)
                if comp is None:
                    reporte.registrar(f, "habilidad sin equivalente en la taxonomía", "habilidades", "no_mapeado", hab)
                    continue
                if metodo != "exacta":
                    reporte.registrar(f, f"habilidad normalizada ({metodo})", "habilidades", "corregido", f"{hab} → {comp}")
                comps.setdefault(comp, []).append(hab)
            ofertas.append({"id_oferta": of.id_oferta, "cargo": of.cargo, "perfil": perfil, "empresa": of.empresa,
                            "nivel": nz.clave(of.nivel), "ciudad": of.ciudad, "publicada": of.publicada})
            for comp, originales in comps.items():
                requisitos.append({"id_oferta": of.id_oferta, "competencia": comp, "nivel_requerido": nivel, "habilidades_originales": "; ".join(originales)})
            reporte.cargado(f)
        return {"dim_oferta_laboral": ofertas, "puente_oferta_competencia": requisitos}


# ---------------------------------------------------------------------------
class FabricaAdaptadores:
    """Fábrica (patrón Factory): crea los adaptadores en el orden correcto.
    La taxonomía va primero porque las demás fuentes se traducen a su lenguaje."""

    _registro: dict[str, type[AdaptadorFuente]] = {
        a.nombre: a
        for a in (AdaptadorTaxonomia, AdaptadorAcademica, AdaptadorEncuestas, AdaptadorOfertaFormativa, AdaptadorEventos, AdaptadorMercadoLaboral)
    }

    @classmethod
    def registrar(cls, adaptador: type[AdaptadorFuente]) -> None:
        cls._registro[adaptador.nombre] = adaptador

    @classmethod
    def crear_todos(cls) -> list[AdaptadorFuente]:
        return [a() for a in cls._registro.values()]

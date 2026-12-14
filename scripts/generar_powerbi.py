"""Genera el proyecto de Power BI (.pbip) del tablero del director a partir de los CSV exportados.

Modelo dimensional en constelación: varias tablas de hechos que comparten las dimensiones de estudiante,
competencia, perfil, actividad y asignatura. ESCO cuelga de competencia y perfil (copo de nieve), los agregados
alimentan gráficas puntuales y las tablas de calidad y linaje son de gobierno del dato, sin relaciones."""
import csv
import itertools
import json
import os
import uuid

RAIZ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analytics", "powerbi")
DATOS = os.path.join(RAIZ, "datos")
SALIDA = os.path.join(RAIZ, "kairo-director")
NOMBRE = "Kairo-Director"
URL = "https://raw.githubusercontent.com/GuillermoUribe03/Kairo/main/analytics/powerbi/datos/"

TABLAS = [
    "dim_estudiante", "dim_competencia", "dim_perfil", "dim_asignatura", "dim_actividad",
    "dim_competencia_esco", "dim_perfil_esco",
    "fact_afinidad", "fact_brecha", "fact_nivel_competencia", "fact_recomendacion", "fact_requerimiento_perfil",
    "fact_historial", "fact_actividad_completada",
    "agg_cobertura_pensum", "agg_mercado_vs_programa", "agg_estudiantes_apoyo",
    "calidad_fuente", "calidad_detalle", "linaje",
]
DECIMALES = {"afinidad", "nivel", "falta", "puntaje", "frecuencia", "requerido", "cobertura_perfil", "pensum", "brecha",
             "demanda_mercado", "formacion_programa", "horas_disponibles", "horas_totales", "semanas", "horas_semana",
             "aporte", "nivel_requerido", "prioridad", "horas"}
ENTEROS = {"semestre", "posicion", "n_ofertas", "creditos", "costo_cop", "cupos", "es_objetivo", "trabaja", "hogar",
           "consentimiento", "tiene_encuesta", "horas_imputadas", "horario_fijo", "leidos", "cargados", "corregidos",
           "imputados", "descartados", "no_mapeados", "nulos", "duplicados", "fuera_de_rango", "registros"}


def columnas(tabla):
    with open(os.path.join(DATOS, tabla + ".csv"), encoding="utf-8-sig") as f:
        return next(csv.reader(f))


TEXTO = {("dim_oferta_laboral", "nivel")}  # "practicante", "junior"...: el mismo nombre que el nivel numérico de otras tablas


def tipo(c, t=None):
    if (t, c) in TEXTO:
        return "string"
    return "double" if c in DECIMALES else "int64" if c in ENTEROS else "string"


def m_tipo(c, t):
    return {"double": "type number", "int64": "Int64.Type", "string": "type text"}[tipo(c, t)]


def tabla_modelo(t):
    cols = columnas(t)
    num = [c for c in cols if tipo(c, t) != "string"]
    pasos = [f'Origen = LeerCsv("{t}.csv")']
    previo = "Origen"
    if num:
        pasos.append(f'Vacios = Table.ReplaceValue(Origen, "", null, Replacer.ReplaceValue, {{{", ".join(json.dumps(c) for c in num)}}})')
        previo = "Vacios"
    tipos = ", ".join(f"{{{json.dumps(c)}, {m_tipo(c, t)}}}" for c in cols)
    pasos.append(f'Tipos = Table.TransformColumnTypes({previo}, {{{tipos}}}, "en-US")')
    expr = "let\n    " + ",\n    ".join(pasos) + "\nin\n    Tipos"
    return {
        "name": t,
        "columns": [{"name": c, "dataType": tipo(c, t), "sourceColumn": c, "summarizeBy": "none"} for c in cols],
        "partitions": [{"name": t, "mode": "import", "source": {"type": "m", "expression": expr}}],
    }


MEDIDAS = [
    ("Estudiantes", "DISTINCTCOUNT ( dim_estudiante[id_estudiante] )", "#,0"),
    ("% con interés definido", "DIVIDE ( CALCULATE ( [Estudiantes], dim_estudiante[interes] <> \"\" ), [Estudiantes] )", "0%"),
    ("Afinidad objetivo promedio", "CALCULATE ( AVERAGE ( fact_afinidad[afinidad] ), fact_afinidad[es_objetivo] = 1 )", "0%"),
    ("Trabajan", "CALCULATE ( [Estudiantes], dim_estudiante[trabaja] = 1 )", "#,0"),
    ("Poca disponibilidad (≤ 4 h)", "CALCULATE ( [Estudiantes], dim_estudiante[horas_disponibles] <= 4 )", "#,0"),
    ("Estudiantes con brecha", "CALCULATE ( DISTINCTCOUNT ( fact_brecha[id_estudiante] ), dim_estudiante[etapa] = \"consolidacion\" )", "#,0"),
    ("% con brecha", "DIVIDE ( [Estudiantes con brecha], CALCULATE ( [Estudiantes], dim_estudiante[etapa] = \"consolidacion\" ) )", "0%"),
    ("Brecha promedio", "AVERAGE ( fact_brecha[falta] )", "0.00"),
    ("Cobertura del pensum", "MAX ( agg_cobertura_pensum[cobertura_perfil] )", "0%"),
    ("Nivel que pide el perfil", "IF ( HASONEVALUE ( agg_cobertura_pensum[nombre_perfil] ), SUM ( agg_cobertura_pensum[requerido] ) )", "0.0"),
    ("Nivel que forma el pensum", "IF ( HASONEVALUE ( agg_cobertura_pensum[nombre_perfil] ), SUM ( agg_cobertura_pensum[pensum] ) )", "0.0"),
    ("% de ofertas que la piden", "SUM ( agg_mercado_vs_programa[demanda_mercado] )", "0%"),
    ("Nivel del programa", "SUM ( agg_mercado_vs_programa[formacion_programa] )", "0.0"),
    ("Demanda proyectada", "DISTINCTCOUNT ( fact_recomendacion[id_estudiante] )", "#,0"),
    ("En plan del semestre", "CALCULATE ( [Demanda proyectada], fact_recomendacion[periodo] = \"este_semestre\" )", "#,0"),
    ("Registros leídos", "SUM ( calidad_fuente[leidos] )", "#,0"),
    ("Valores corregidos", "SUM ( calidad_fuente[corregidos] )", "#,0"),
    ("Registros descartados", "SUM ( calidad_fuente[descartados] )", "#,0"),
    ("Habilidades no mapeadas", "SUM ( calidad_fuente[no_mapeados] )", "#,0"),
]

RELACIONES = [
    ("dim_estudiante", "id_estudiante", ["fact_afinidad", "fact_brecha", "fact_nivel_competencia", "fact_recomendacion", "fact_historial", "fact_actividad_completada",
                                         "agg_estudiantes_apoyo"]),
    ("dim_competencia", "codigo", ["fact_nivel_competencia", "fact_brecha", "fact_requerimiento_perfil", "agg_mercado_vs_programa", "dim_competencia_esco"]),
    ("dim_perfil", "codigo", ["fact_afinidad", "fact_requerimiento_perfil", "fact_brecha", "agg_cobertura_pensum", "dim_perfil_esco"]),
    ("dim_actividad", "id_actividad", ["fact_recomendacion", "fact_actividad_completada"]),
    ("dim_asignatura", "codigo", ["fact_historial"]),
]
COL_HACIA = {"dim_estudiante": "id_estudiante", "dim_competencia": "competencia", "dim_perfil": "perfil",
             "dim_actividad": "id_actividad", "dim_asignatura": "codigo_asignatura"}


def modelo():
    tablas = [tabla_modelo(t) for t in TABLAS]
    tablas.append({
        "name": "_Medidas",
        "columns": [{"name": "Oculta", "dataType": "string", "sourceColumn": "Oculta", "isHidden": True}],
        "partitions": [{"name": "_Medidas", "mode": "import", "source": {"type": "m", "expression": "#table(type table [Oculta = text], {})"}}],
        "measures": [{"name": n, "expression": e, "formatString": f} for n, e, f in MEDIDAS],
    })
    rels = []
    for desde, clave, hacia in RELACIONES:
        for t in hacia:
            col = "id" if t == "agg_estudiantes_apoyo" else COL_HACIA[desde]
            rels.append({"name": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{desde}-{t}")), "fromTable": t, "fromColumn": col,
                         "toTable": desde, "toColumn": clave})
    leer = ("(archivo as text) as table =>\nlet\n"
            "    Ruta = CarpetaDatos & archivo,\n"
            "    Binario = if Text.StartsWith(CarpetaDatos, \"http\") then Web.Contents(Ruta) else File.Contents(Ruta),\n"
            "    Csv = Csv.Document(Binario, [Delimiter = \",\", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),\n"
            "    Encabezados = Table.PromoteHeaders(Csv, [PromoteAllScalars = true])\n"
            "in\n    Encabezados")
    return {
        "compatibilityLevel": 1567,
        "model": {
            "culture": "es-ES",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "sourceQueryCulture": "es-CO",
            "dataAccessOptions": {"legacyRedirects": True, "returnErrorValuesAsNull": True},
            "tables": tablas,
            "relationships": rels,
            "expressions": [
                {"name": "CarpetaDatos", "kind": "m",
                 "expression": f'"{URL}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]',
                 "annotations": [{"name": "PBI_ResultType", "value": "Text"}]},
                {"name": "LeerCsv", "kind": "m", "expression": leer,
                 "annotations": [{"name": "PBI_ResultType", "value": "Function"}]},
            ],
            "annotations": [{"name": "__PBI_TimeIntelligenceEnabled", "value": "0"}],
        },
    }


# ---------- Informe (formato PBIR-Legacy: report.json) ----------

_CONTADOR = itertools.count()


def nombre_visual():
    """Nombre estable: regenerar el proyecto no cambia los identificadores."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"kairo-visual-{next(_CONTADOR)}").hex[:20]


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def campo(ent, prop, medida=False):
    return {"ent": ent, "prop": prop, "medida": medida}


def visual(tipo_v, x, y, w, h, roles, titulo=None, orden=None, objetos=None, z=0):
    entidades = []
    for fs in roles.values():
        for f in fs:
            if f["ent"] not in entidades:
                entidades.append(f["ent"])
    alias = {e: f"t{i}" for i, e in enumerate(entidades)}

    def expr(f):
        k = "Measure" if f["medida"] else "Column"
        return {k: {"Expression": {"SourceRef": {"Source": alias[f["ent"]]}}, "Property": f["prop"]}}

    select, proy, vistos = [], {}, set()
    for rol, fs in roles.items():
        proy[rol] = []
        for f in fs:
            ref = f"{f['ent']}.{f['prop']}"
            if ref not in vistos:
                vistos.add(ref)
                select.append({**expr(f), "Name": ref})
            proy[rol].append({"queryRef": ref})
    consulta = {"Version": 2, "From": [{"Name": a, "Entity": e, "Type": 0} for e, a in alias.items()], "Select": select}
    if orden:
        consulta["OrderBy"] = [{"Direction": orden[1], "Expression": expr(orden[0])}]
    sv = {"visualType": tipo_v, "projections": proy, "prototypeQuery": consulta, "drillFilterOtherVisuals": True}
    if objetos:
        sv["objects"] = objetos
    if titulo:
        color = {"solid": {"color": lit("'#16263F'")}}
        sv["vcObjects"] = {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{titulo}'"), "fontColor": color,
                                                    "fontSize": lit("12D"), "bold": lit("true")}}]}
    nombre = nombre_visual()
    cfg = {"name": nombre, "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h}}], "singleVisual": sv}
    return {"x": x, "y": y, "z": z, "width": w, "height": h, "config": json.dumps(cfg, ensure_ascii=False), "filters": "[]"}


def texto(x, y, w, h, linea1, linea2=None):
    parrafos = [{"textRuns": [{"value": linea1, "textStyle": {"fontWeight": "bold", "fontSize": "20pt", "color": "#16263f"}}]}]
    if linea2:
        parrafos.append({"textRuns": [{"value": linea2, "textStyle": {"fontSize": "11pt", "color": "#586071"}}]})
    cfg = {"name": nombre_visual(), "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": 0, "width": w, "height": h}}],
           "singleVisual": {"visualType": "textbox", "drillFilterOtherVisuals": True,
                            "objects": {"general": [{"properties": {"paragraphs": parrafos}}]}}}
    return {"x": x, "y": y, "z": 0, "width": w, "height": h, "config": json.dumps(cfg, ensure_ascii=False), "filters": "[]"}


M = lambda p: campo("_Medidas", p, True)  # noqa: E731
C = campo
AVISO = "Datos SIMULADOS · Kairo · Universidad Católica Luis Amigó (reto técnico)"


def filtro_perfil(valor):
    """Selección inicial del segmentador: un solo perfil a la vez."""
    col = {"Column": {"Expression": {"SourceRef": {"Source": "a"}}, "Property": "nombre_perfil"}}
    filtro = {"Version": 2, "From": [{"Name": "a", "Entity": "agg_cobertura_pensum", "Type": 0}],
              "Where": [{"Condition": {"In": {"Expressions": [col], "Values": [[{"Literal": {"Value": f"'{valor}'"}}]]}}}]}
    return {"general": [{"properties": {"filter": {"filter": filtro}}}], "selection": [{"properties": {"singleSelect": lit("true")}}]}


def pagina(nombre, titulo, subtitulo, visuales):
    return {"name": uuid.uuid5(uuid.NAMESPACE_URL, nombre).hex[:20], "displayName": nombre, "displayOption": 1,
            "width": 1280, "height": 720, "config": "{}", "filters": "[]",
            "visualContainers": [texto(24, 12, 1232, 70, titulo, subtitulo)] + visuales}


def informe():
    tarjetas = [M("Estudiantes"), M("% con interés definido"), M("Afinidad objetivo promedio"), M("Trabajan"), M("Poca disponibilidad (≤ 4 h)")]
    p1 = pagina("Resumen", "¿Cómo está el programa?", AVISO, [
        visual("card", 24 + i * 248, 92, 232, 110, {"Values": [m]}) for i, m in enumerate(tarjetas)
    ] + [
        visual("clusteredBarChart", 24, 218, 600, 480, {"Category": [C("agg_cobertura_pensum", "nombre_perfil")], "Y": [M("Cobertura del pensum")]},
               "Cuánto de lo que pide cada perfil cubre el pensum", (M("Cobertura del pensum"), 2)),
        visual("clusteredBarChart", 648, 218, 608, 480, {"Category": [C("dim_competencia", "nombre")], "Y": [M("% con brecha")]},
               "Estudiantes en consolidación con brecha, por competencia", (M("% con brecha"), 2)),
    ])
    p2 = pagina("Pensum y mercado", "¿Qué le falta al pensum frente a la industria?", "Pregunta 1 del reto · " + AVISO, [
        visual("slicer", 24, 92, 300, 200, {"Values": [C("agg_cobertura_pensum", "nombre_perfil")]}, "Elige un perfil", objetos=filtro_perfil("Analista o científico de datos")),
        visual("clusteredBarChart", 340, 92, 916, 300,
               {"Category": [C("agg_cobertura_pensum", "nombre")], "Y": [M("Nivel que pide el perfil"), M("Nivel que forma el pensum")]},
               "Lo que pide el perfil frente a lo que forma el pensum (0 a 3)", (M("Nivel que pide el perfil"), 2)),
        visual("clusteredBarChart", 24, 408, 1232, 290, {"Category": [C("agg_mercado_vs_programa", "nombre")], "Y": [M("% de ofertas que la piden")]},
               "Competencias más pedidas en las ofertas laborales", (M("% de ofertas que la piden"), 2)),
    ])
    p3 = pagina("Estudiantes", "¿Qué les interesa y cuánto tiempo tienen?", "Preguntas 2 y 3 del reto · " + AVISO, [
        visual("columnChart", 24, 92, 610, 300, {"Category": [C("dim_estudiante", "semestre")], "Series": [C("dim_estudiante", "interes")], "Y": [M("Estudiantes")]},
               "Interés por semestre"),
        visual("clusteredColumnChart", 650, 92, 606, 300, {"Category": [C("dim_estudiante", "horas_disponibles")], "Y": [M("Estudiantes")]},
               "Horas libres por semana"),
        visual("tableEx", 24, 408, 1232, 290, {"Values": [C("agg_estudiantes_apoyo", c) for c in ["id", "semestre", "perfil", "afinidad", "horas", "motivos"]]},
               "Estudiantes que necesitan apoyo", (C("agg_estudiantes_apoyo", "prioridad"), 2)),
    ])
    p4 = pagina("Oferta y demanda", "¿Qué oferta se va a necesitar?", "Preguntas 1 y 5 del reto · " + AVISO, [
        visual("tableEx", 24, 92, 1232, 606,
               {"Values": [C("dim_actividad", "nombre"), C("dim_actividad", "tipo"), C("dim_actividad", "proveedor"), C("dim_actividad", "modalidad"),
                           M("Demanda proyectada"), M("En plan del semestre")]},
               "Estudiantes a quienes se les recomienda cada actividad", (M("Demanda proyectada"), 2)),
    ])
    calidad = [M("Registros leídos"), M("Valores corregidos"), M("Registros descartados"), M("Habilidades no mapeadas")]
    p5 = pagina("Calidad de datos", "¿Los datos son confiables?", "Resultado del pipeline · " + AVISO, [
        visual("card", 24 + i * 310, 92, 294, 110, {"Values": [m]}) for i, m in enumerate(calidad)
    ] + [
        visual("tableEx", 24, 218, 1232, 200, {"Values": [C("calidad_fuente", c) for c in ["fuente", "leidos", "cargados", "corregidos", "imputados", "descartados", "no_mapeados"]]},
               "Calidad por fuente"),
        visual("tableEx", 24, 432, 1232, 266, {"Values": [C("calidad_detalle", c) for c in ["fuente", "regla", "accion", "registros", "ejemplo"]]},
               "Reglas aplicadas", (C("calidad_detalle", "registros"), 2)),
    ])
    cfg = {"version": "5.43", "themeCollection": {"customTheme": {"name": "Kairo.json", "version": "5.43", "type": 1}},
           "activeSectionIndex": 0, "defaultDrillFilterOtherVisuals": True,
           "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": 1}}
    return {
        "config": json.dumps(cfg),
        "layoutOptimization": 0,
        "resourcePackages": [{"resourcePackage": {"name": "RegisteredResources", "type": 1, "disabled": False,
                                                  "items": [{"type": 202, "path": "Kairo.json", "name": "Kairo.json"}]}}],
        "sections": [dict(p, ordinal=i) for i, p in enumerate([p1, p2, p3, p4, p5])],
    }


TEMA = {
    "name": "Kairo",
    "dataColors": ["#2f6f9f", "#e3a23b", "#7a5ba6", "#c0564c", "#2a8c7e", "#16263f", "#8a5300", "#586071"],
    "background": "#faf7f1", "foreground": "#27303d", "tableAccent": "#e3a23b",
    "good": "#2a8c7e", "neutral": "#e3a23b", "bad": "#c0564c",
    "textClasses": {"title": {"color": "#16263f", "fontSize": 13}, "label": {"color": "#27303d", "fontSize": 11},
                    "callout": {"color": "#16263f", "fontSize": 30}},
    "visualStyles": {"page": {"*": {"background": [{"color": {"solid": {"color": "#efeae1"}}, "transparency": 0}]}},
                     "*": {"*": {"background": [{"color": {"solid": {"color": "#faf7f1"}}, "transparency": 0}]}}},
}


def escribir(ruta, contenido):
    ruta = os.path.join(SALIDA, ruta)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(contenido if isinstance(contenido, str) else json.dumps(contenido, ensure_ascii=False, indent=2))


escribir(f"{NOMBRE}.pbip", {"version": "1.0", "artifacts": [{"report": {"path": f"{NOMBRE}.Report"}}], "settings": {"enableAutoRecovery": True}})
escribir(f"{NOMBRE}.SemanticModel/definition.pbism", {"version": "1.0", "settings": {}})
escribir(f"{NOMBRE}.SemanticModel/model.bim", modelo())
escribir(f"{NOMBRE}.Report/definition.pbir", {"version": "1.0", "datasetReference": {"byPath": {"path": f"../{NOMBRE}.SemanticModel"}, "byConnection": None}})
escribir(f"{NOMBRE}.Report/report.json", informe())
escribir(f"{NOMBRE}.Report/StaticResources/RegisteredResources/Kairo.json", TEMA)
escribir(".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
print("ok")

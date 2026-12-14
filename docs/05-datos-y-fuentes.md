# 05. Datos y fuentes

> **Todos los datos son SIMULADOS.** Los genera `scripts/generate_data.py` con semilla fija (42), así que dos ejecuciones producen exactamente los mismos archivos (prueba `test_generador_reproducible`). Los nombres de certificaciones son públicos y sus duraciones, aproximadas. El pensum de Ingeniería de Sistemas es **ilustrativo**.

## Las 6 fuentes simuladas

Cada fuente se sirve como una API independiente en `/mock/<fuente>` (`mock-apis/kairo_mock/app.py`), con su propio formato, como pasaría en la universidad real. Algunas traen **problemas de calidad a propósito** para demostrar el tratamiento.

| Fuente | Representa | Endpoints | Volumen | Problemas intencionales |
|---|---|---|---|---|
| `api-academica` | Sistema académico | `/programas`, `/asignaturas`, `/historial?pagina=` (envoltorio `pagina`/`total_paginas`, en español) | 1 programa, 44 asignaturas, 5.034 registros de historial | Códigos `IS-102`, `is102`, `IS 102`; 91 duplicados; 36 notas fuera de [0, 5] |
| `api-encuestas` | Encuesta de intereses y disponibilidad | `/respuestas` | 191 respuestas (9 estudiantes no respondieron) | Campos vacíos; texto libre ("quiero ser desarrollador", "no sé"); "Sí/si/SI/1"; horas como texto o fuera de rango |
| `api-oferta-formativa` | Catálogos de academias y aliados | `/catalogo` | 33 ítems (cursos, certificaciones, diplomados, retos) | Duración en horas, semanas o meses; dedicación vacía; competencias con nombres libres |
| `api-eventos` | Charlas, mentorías y retos de expertos | `/eventos` | 20 eventos | Fechas `2026-10-02`, `02/10/2026`, `2 oct 2026` |
| `api-mercado-laboral` | Ofertas de empleo y práctica | `/ofertas?page=&size=` (envoltorio `count`/`next`/`results`, en inglés) | 152 ofertas | Habilidades escritas de muchas formas ("Python 3", "python", "programación en Python", "Pyhton", "PowerBI") |
| `taxonomia-competencias` | Referencia propia enlazada con **ESCO v1.2.0** | `/competencias`, `/perfiles` | 12 competencias, 4 perfiles, 17 conceptos y 7 ocupaciones ESCO | Ninguno: es la referencia, con sinónimos por competencia y enlace a ESCO verificado en la API oficial (ADR-0008) |

## Tratamiento por fuente (resultados reales del pipeline)

| Fuente | Leídos | Cargados | Corregidos | Imputados | Descartados | No mapeados |
|---|---|---|---|---|---|---|
| api-academica | 5.034 | 4.907 | 1.375 | 0 | 127 | 0 |
| api-encuestas | 191 | 191 | 252 | 81 | 0 | 0 |
| api-eventos | 20 | 20 | 12 | 0 | 0 | 0 |
| api-mercado-laboral | 152 | 152 | 75 | 0 | 0 | 29 |
| api-oferta-formativa | 33 | 33 | 22 | 5 | 0 | 0 |
| taxonomia-competencias | 16 | 16 | 0 | 0 | 0 | 0 |

Un registro puede tener varias correcciones (código y modalidad, por ejemplo), por eso "corregidos" puede superar a "leídos".

### Reglas aplicadas

| Fuente | Regla | Acción | Registros | Ejemplo |
|---|---|---|---|---|
| academica | Código con formato mixto | Corregido | 1.375 | `IS 102` → `IS-102` |
| academica | Registro duplicado (estudiante + asignatura + periodo) | Descartado | 91 | `EST-0001 IS-204` |
| academica | Nota fuera de [0, 5] | Descartado | 36 | `5.8` |
| encuestas | Texto libre normalizado a perfil | Corregido | 134 | "quiero ser desarrollador" → SOFT |
| encuestas | Modalidad sin normalizar | Corregido | 118 | "Virtual" → `virtual` |
| encuestas | Interés sin perfil reconocible | Imputado (sin perfil) | 35 | "no sé" |
| encuestas | Campos vacíos (modalidad, horas, trabaja) | Imputado | 35 | `''` |
| encuestas | Estudiante sin encuesta | Imputado (valores por defecto) | 9 | `EST-0007` |
| encuestas | Horas fuera de [0, 60] | Imputado | 2 | `80` |
| eventos | Fecha distinta de ISO 8601 | Corregido | 11 | `02/10/2026` → `2026-10-02` |
| mercado | Habilidad normalizada por contenido | Corregido | 69 | "buena comunicación" → COM |
| mercado | Habilidad normalizada por coincidencia difusa | Corregido | 6 | "reactjs" → WEB |
| mercado | Habilidad sin equivalente | **No mapeado** (se reporta, no se adivina) | 29 | "K8s" |
| oferta | Duración en semanas o meses | Corregido | 17 | "6 meses" → 260 h |
| oferta | Dedicación semanal vacía | Imputado (horas ÷ semanas) | 5 | `OF-09` |

**Imputaciones explícitas:** si un estudiante no reporta horas se suponen **6 h/semana** (`HORAS_POR_DEFECTO`) y se marca `horas_imputadas = 1`; la interfaz lo avisa. Si no reporta si trabaja, se supone que no.

**Normalización de habilidades (ADR-0006):** limpiar texto → sinónimo exacto → sinónimo contenido o forma compacta ("PowerBI") → coincidencia difusa (`difflib`, umbral 0,8). Lo que no pasa ningún filtro queda **no mapeado** y visible en el panel de admin.

## Modelo dimensional (diccionario de datos)

Almacén: `data/warehouse/kairo.db` (SQLite). Se exporta a `analytics/powerbi/datos/*.csv`.

### Dimensiones

| Tabla | Filas | Columnas |
|---|---|---|
| `dim_estudiante` | 200 | `id_estudiante` (seudónimo EST-NNNN), `programa`, `semestre` (1 a 10), `periodo_ingreso`, `etapa` (exploracion/consolidacion), `interes` (perfil o vacío), `interes_anterior`, `horas_disponibles`, `horas_imputadas` (0/1), `trabaja` (0/1), `hogar` (0/1), `modalidad_preferida`, `consentimiento` (0/1), `tiene_encuesta` (0/1) |
| `dim_competencia` | 12 | `codigo` (PROG, BD, EST, ML, WEB, RED, SEG, NUBE, ISW, BI, COM, GP), `nombre`, `descripcion` |
| `dim_perfil` | 4 | `codigo` (DATOS, SOFT, CIBER, CLOUD), `nombre`, `n_ofertas` |
| `dim_competencia_esco` | 17 | `competencia`, `esco_uri`, `esco_etiqueta` (español oficial), `esco_tipo` (conocimiento o capacidad) |
| `dim_perfil_esco` | 7 | `perfil`, `esco_uri`, `esco_etiqueta`, `codigo_esco` (empieza por el grupo ISCO-08, por ejemplo 2511.4) |
| `dim_asignatura` | 44 | `codigo`, `nombre`, `semestre`, `creditos` |
| `dim_actividad` | 53 | `id_actividad`, `nombre`, `proveedor`, `tipo`, `origen` (oferta/evento), `horas_totales`, `semanas`, `horas_semana`, `modalidad`, `horario_fijo`, `costo_cop`, `fecha` (solo eventos), `cupos`, `fuente` |
| `dim_oferta_laboral` | 152 | `id_oferta`, `cargo`, `perfil` (inferido del cargo), `empresa` (simulada), `nivel`, `ciudad`, `publicada` |

### Puentes (muchos a muchos con competencias)

| Tabla | Filas | Columnas |
|---|---|---|
| `puente_asignatura_competencia` | 55 | `codigo_asignatura`, `competencia`, `aporte` (0 a 1,5) |
| `puente_actividad_competencia` | 95 | `id_actividad`, `competencia`, `aporte` (según tipo: charla 0,25 … diplomado 1,0) |
| `puente_oferta_competencia` | 658 | `id_oferta`, `competencia`, `nivel_requerido` (según seniority), `habilidades_originales` (linaje del texto crudo) |

### Hechos

| Tabla | Filas | Grano | Columnas |
|---|---|---|---|
| `fact_historial` | 4.441 | estudiante × asignatura × periodo | `periodo`, `nota` (**no se exporta a Power BI**), `estado` (aprobada/reprobada/en_curso) |
| `fact_actividad_completada` | 222 | estudiante × actividad | Solo actividades anteriores a la fecha de corte |
| `fact_requerimiento_perfil` | 33 | perfil × competencia | `frecuencia` en las ofertas del perfil, `requerido` (0 a 3), `n_ofertas` |
| `fact_nivel_competencia` | 2.400 | estudiante × competencia | `nivel` (0 a 3) |
| `fact_afinidad` | 800 | estudiante × perfil | `afinidad` (0 a 1), `es_objetivo` |
| `fact_brecha` | 757 | estudiante × competencia | `perfil`, `falta` |
| `fact_recomendacion` | 1.182 | estudiante × actividad | `posicion`, `puntaje`, `periodo` (este_semestre/siguiente_semestre/intersemestral), `perfil_beneficiado` |

### Gobierno de datos

| Tabla | Contenido |
|---|---|
| `calidad_fuente` | Una fila por fuente: leídos, cargados, corregidos, imputados, descartados, no mapeados, nulos, duplicados, fuera de rango |
| `calidad_detalle` | Una fila por regla aplicada, con acción, conteo y un ejemplo |
| `linaje` | Para cada tabla: fuente, endpoint y transformaciones aplicadas |
| `meta` | Fecha de corte, fecha de generación y aviso de datos simulados |

## Linaje

Cada tabla del almacén registra de qué fuente y endpoint viene y qué se le hizo (tabla `linaje`, pestaña "Linaje" del panel de admin). Los hechos calculados indican la fórmula del motor que los produjo. Ejemplo: `fact_requerimiento_perfil` ← `api-mercado-laboral /ofertas` ← "requerido = redondeo a 0,5 de 3 × frecuencia".

## Privacidad

Kairo se diseñó siguiendo la **Ley 1581 de 2012 (Habeas Data)** y su Decreto 1377 de 2013:

| Principio | Cómo se aplica |
|---|---|
| Finalidad | Los datos académicos se usan solo para orientar al estudiante y planear la oferta |
| Seudonimización | IDs `EST-NNNN`, sin nombres, documentos ni correos |
| Consentimiento | Las empresas solo ven estudiantes con `consentimiento = 1` (61 de 93 elegibles en la simulación) |
| Minimización | Las empresas ven competencias, afinidades, certificaciones, retos y una **banda de avance** (no el semestre exacto). Nunca notas, interés declarado, horas, trabajo ni hogar (prueba `test_empresas_solo_ven_consentimiento_y_nunca_notas`) |
| Acceso por roles | Cada rol tiene su servicio y su endpoint; en producción iría detrás de autenticación institucional |
| Datos sensibles | La situación laboral y de hogar solo se usan para ajustar recomendaciones y, agregadas, en el tablero del director |
| Power BI | `fact_historial` se exporta **sin notas**; "Publicar en la web" solo con datos simulados |

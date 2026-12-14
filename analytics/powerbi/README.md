# Tablero del programa en Power BI

Guía para armar el tablero del director en **Power BI Desktop** en unos 30 minutos con las tablas que exporta el pipeline. **Todos los datos son simulados**, así que el informe se puede publicar con "Publicar en la web" sin exponer datos reales.

## Abrir el tablero ya armado (recomendado)

El tablero está listo como **proyecto de Power BI** (`.pbip`, formato de texto que se puede versionar) en `kairo-director/`:

1. Abre `kairo-director/Kairo-Director.pbip` con Power BI Desktop.
2. Pulsa **Actualizar** (Inicio → Actualizar). Si pregunta cómo conectarse a `raw.githubusercontent.com`, elige **Anónimo** → Conectar. No hace falta iniciar sesión.
3. Para usar los CSV de tu equipo en lugar de los de GitHub: **Transformar datos → Editar parámetros → `CarpetaDatos`** y escribe la ruta de `analytics/powerbi/datos/` terminada en `\`.

Incluye: 20 tablas del modelo dimensional en **constelación** (varias tablas de hechos que comparten las dimensiones de estudiante, competencia, perfil, actividad y asignatura), sus relaciones, 19 medidas DAX y 5 páginas (Resumen, Pensum y mercado, Estudiantes, Oferta y demanda, Calidad de datos), con la paleta de Kairo. Lo genera `scripts/generar_powerbi.py` a partir de las columnas de los CSV; si quieres guardarlo como un solo archivo, usa **Archivo → Guardar como → .pbix**.

El frontend muestra además un **tablero alternativo** con las mismas métricas (rol "Director de programa"), para quien no tenga Power BI.

Las secciones siguientes explican cómo armarlo a mano, paso a paso.

## 1. Generar o actualizar los datos

```bash
python run.py --solo-pipeline
```

Los CSV quedan en `analytics/powerbi/datos/` (UTF-8, separador coma, **punto decimal**).

| Archivo | Tipo | Grano (una fila por…) |
|---|---|---|
| `dim_estudiante.csv` | Dimensión | estudiante (seudónimo, semestre, etapa, interés, horas, trabaja, hogar, consentimiento) |
| `dim_competencia.csv` | Dimensión | competencia (12) |
| `dim_perfil.csv` | Dimensión | perfil profesional (4) |
| `dim_competencia_esco.csv` | Dimensión | concepto ESCO enlazado con una competencia (17) |
| `dim_perfil_esco.csv` | Dimensión | ocupación ESCO enlazada con un perfil (7), con su código |
| `dim_asignatura.csv` | Dimensión | asignatura del pensum ilustrativo |
| `dim_actividad.csv` | Dimensión | curso, certificación, diplomado, charla, mentoría o reto |
| `dim_oferta_laboral.csv` | Dimensión | oferta laboral simulada |
| `puente_*_competencia.csv` | Puente | asignatura/actividad/oferta × competencia |
| `fact_nivel_competencia.csv` | Hecho | estudiante × competencia (nivel 0 a 3) |
| `fact_afinidad.csv` | Hecho | estudiante × perfil (afinidad 0 a 1, `es_objetivo`) |
| `fact_brecha.csv` | Hecho | estudiante × competencia que le falta para su perfil objetivo |
| `fact_recomendacion.csv` | Hecho | estudiante × actividad recomendada (posición, puntaje, periodo) |
| `fact_requerimiento_perfil.csv` | Hecho | perfil × competencia (frecuencia en ofertas y nivel requerido) |
| `fact_historial.csv` | Hecho | estudiante × asignatura (estado, **sin notas**) |
| `fact_actividad_completada.csv` | Hecho | estudiante × actividad completada |
| `agg_cobertura_pensum.csv` | Agregado | perfil × competencia: lo que forma el pensum frente a lo que pide la industria |
| `agg_mercado_vs_programa.csv` | Agregado | competencia: % de ofertas que la piden frente al nivel del pensum |
| `agg_estudiantes_apoyo.csv` | Agregado | estudiante en consolidación con motivos de apoyo |
| `calidad_fuente.csv`, `calidad_detalle.csv`, `linaje.csv` | Gobierno | calidad por fuente, reglas aplicadas y linaje |

## 2. Cargar los datos (5 min)

1. Power BI Desktop → **Obtener datos → Texto/CSV**. Carga los archivos `dim_*`, `fact_*`, `agg_*` y `calidad_fuente`.
2. Si tu Windows está en español (coma decimal): en **Transformar datos**, selecciona las columnas numéricas (`afinidad`, `nivel`, `falta`, `puntaje`, `frecuencia`, `requerido`, `cobertura*`, `demanda_mercado`, `formacion_programa`, `horas_disponibles`) → clic derecho → **Cambiar tipo → Usar configuración regional… → Número decimal, Inglés (Estados Unidos)**. Otra opción: **Archivo → Opciones → Configuración regional** del archivo actual en "Inglés (Estados Unidos)" antes de cargar.
3. Las columnas `trabaja`, `hogar`, `consentimiento`, `es_objetivo` y `horas_imputadas` vienen como 0/1: cámbialas a **Verdadero/Falso**.

## 3. Relaciones (5 min)

En la vista de **Modelo**, crea (uno a varios, dirección simple):

| Desde (1) | Hacia (varios) |
|---|---|
| `dim_estudiante[id_estudiante]` | `fact_afinidad`, `fact_nivel_competencia`, `fact_brecha`, `fact_recomendacion`, `fact_historial`, `fact_actividad_completada` |
| `dim_competencia[codigo]` | `fact_nivel_competencia[competencia]`, `fact_brecha[competencia]`, `fact_requerimiento_perfil[competencia]`, `agg_mercado_vs_programa[competencia]` |
| `dim_perfil[codigo]` | `fact_afinidad[perfil]`, `fact_requerimiento_perfil[perfil]`, `fact_brecha[perfil]`, `agg_cobertura_pensum[perfil]` |
| `dim_actividad[id_actividad]` | `fact_recomendacion[id_actividad]`, `fact_actividad_completada[id_actividad]` |

## 4. Medidas DAX (5 min)

```DAX
Estudiantes = DISTINCTCOUNT ( dim_estudiante[id_estudiante] )
Afinidad objetivo promedio = CALCULATE ( AVERAGE ( fact_afinidad[afinidad] ), fact_afinidad[es_objetivo] = TRUE () )
Estudiantes con brecha = DISTINCTCOUNT ( fact_brecha[id_estudiante] )
% con brecha = DIVIDE ( [Estudiantes con brecha], CALCULATE ( [Estudiantes], dim_estudiante[etapa] = "consolidacion" ) )
Brecha promedio = AVERAGE ( fact_brecha[falta] )
Demanda proyectada = DISTINCTCOUNT ( fact_recomendacion[id_estudiante] )
En plan del semestre = CALCULATE ( [Demanda proyectada], fact_recomendacion[periodo] = "este_semestre" )
Poca disponibilidad = CALCULATE ( [Estudiantes], dim_estudiante[horas_disponibles] <= 4 )
% con interés definido = DIVIDE ( CALCULATE ( [Estudiantes], NOT ISBLANK ( dim_estudiante[interes] ) ), [Estudiantes] )
```

## 5. Páginas sugeridas (15 min)

| Página | Visual | Campos | Pregunta del reto |
|---|---|---|---|
| **Resumen** | 4 tarjetas | `Estudiantes`, `% con interés definido`, `Afinidad objetivo promedio`, `Poca disponibilidad` | Todas |
| **Cobertura del pensum** | Barras agrupadas | Eje `competencia` (nombre), valores `pensum` y `requerido` de `agg_cobertura_pensum`; segmentador por `nombre_perfil` | 1 |
| **Mercado vs. programa** | Barras agrupadas | `agg_mercado_vs_programa`: `demanda_mercado` y `formacion_programa` por `nombre` | 1 |
| **Brechas** | Barras + matriz | `% con brecha` y `Brecha promedio` por `dim_competencia[nombre]`; segmentador por perfil y semestre | 1 y 2 |
| **Intereses** | Columnas apiladas 100 % | Eje `dim_estudiante[semestre]`, leyenda `interes`, valor `Estudiantes` | 2 |
| **Disponibilidad** | Histograma + tarjetas | `horas_disponibles` (agrupado en rangos 0-2, 3-4, 5-8, 9-12, 13+), segmentadores `trabaja` y `hogar` | 3 |
| **Demanda de la oferta** | Tabla | `dim_actividad[nombre]`, `tipo`, `proveedor`, `Demanda proyectada`, `En plan del semestre` | 1 y 5 |
| **Apoyo** | Tabla | `agg_estudiantes_apoyo`: `id`, `semestre`, `perfil`, `afinidad`, `horas`, `motivos` | 3 y 5 |
| **Calidad de datos** | Tabla | `calidad_fuente` completa | Transversal |

Paleta sugerida (la misma del frontend): azul noche `#14213D`, ámbar `#F2A541`, datos `#2A6F97`, software `#6A4C93`, ciberseguridad `#B23A48`, cloud `#1F8A7D`.

## 6. Publicar y embeber en Kairo

1. Abre `kairo-director/Kairo-Director.pbip` (o el `.pbix` que hayas guardado).
2. **Publicar → Mi área de trabajo** (requiere cuenta de Power BI).
3. En el servicio de Power BI: **Archivo → Insertar informe → Publicar en la web (público)**. Copia la URL del `iframe`.
4. Define la variable de entorno del frontend y vuelve a compilar:

```bash
# frontend/.env.local
VITE_POWERBI_URL=https://app.powerbi.com/view?r=...
```

> "Publicar en la web" hace público el informe: úsalo **solo con datos simulados**. Con datos reales, la opción es Power BI Embedded con seguridad por filas (ver `docs/09-hoja-de-ruta.md`).

## Opción avanzada (fase futura): Power BI Embedded

Para datos reales: aplicación registrada en Microsoft Entra ID, capacidad Embedded (SKU A) o Premium/Fabric, la API REST de Power BI para generar *embed tokens* desde el backend de Kairo, y seguridad a nivel de fila (RLS) para que cada director vea solo su programa. Requiere licencias, por eso queda en la hoja de ruta.

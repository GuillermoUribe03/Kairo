# ADR-0004: Pipeline encadenado, validación con pydantic y modelo dimensional en SQLite

- **Estado:** Aceptado provisional (modo autónomo)
- **Fecha:** 2026-12-13    **Fase:** 3
- **Aprobado por el humano:** Pendiente
- **Pregunta del reto relacionada (B4):** 1 (y transversal: fuentes y tratamiento de datos)

## Contexto
Hay que consumir 6 fuentes independientes con formatos y problemas distintos, dejar evidencia de cada corrección (el jurado evalúa "fuentes y tratamiento de los datos") y alimentar a la vez el motor, la API, el frontend y Power BI.

## Opciones consideradas
### Opción A: Adaptador por fuente + pasos encadenados + pydantic + SQLite con esquema estrella
- Pros: cada fuente se traduce en un solo lugar (Adapter); los pasos (extraer → transformar → integrar → requisitos → cargar → hechos) se prueban por separado; pydantic valida registro a registro y permite contar descartes por regla; SQLite viene con Python; las tablas `dim_*`, `fact_*` y `puente_*` se exportan tal cual a Power BI.
- Contras: más archivos que un script único.
- Costo: 1,5 h.
### Opción B: Un script de pandas por fuente y validación con pandera
- Pros: muy compacto; pandera valida DataFrames enteros.
- Contras: una dependencia más; la validación por DataFrame descarta en bloque y hace más difícil registrar el ejemplo y la regla de cada problema; mezcla extracción y limpieza.
- Costo: 1 h.

## Decisión
Opción A. Las fuentes se consumen **por HTTP** (rutas, paginación por página y por cursor `next`, envoltorios distintos), igual que contra sistemas reales. Por defecto se usa la app simulada en proceso con el cliente de pruebas de FastAPI (mismo protocolo, sin abrir puertos); con `KAIRO_MOCK_BASE_URL` se consume por la red.

Modelo dimensional:
- **Dimensiones:** `dim_estudiante`, `dim_competencia`, `dim_perfil`, `dim_asignatura`, `dim_actividad`, `dim_oferta_laboral`.
- **Puentes (muchos a muchos con la competencia):** `puente_asignatura_competencia`, `puente_actividad_competencia`, `puente_oferta_competencia`.
- **Hechos:** `fact_historial`, `fact_actividad_completada`, `fact_requerimiento_perfil`, `fact_nivel_competencia`, `fact_afinidad`, `fact_recomendacion`, `fact_brecha`.
- **Gobierno:** `calidad_fuente`, `calidad_detalle`, `linaje`, `meta`.

## Consecuencias
- Cada dato del tablero se rastrea a su fuente y a su regla (`linaje`, `calidad_detalle`).
- Los hechos del motor se precalculan para 200 estudiantes en menos de 1 segundo; a mayor escala habría que calcularlos de forma incremental.

## Cómo explicarlo al jurado
"Cada fuente tiene un adaptador que sabe pedir sus datos y traducirlos a nuestro lenguaje. El pipeline es una cadena de pasos pequeños, y cada corrección queda registrada con su regla y un ejemplo. El resultado es un modelo dimensional que consumen igual el motor, la API y Power BI."

> **Precisión (2026-12-14):** el modelo es una **constelación**, no una estrella única: varias tablas de hechos comparten las mismas dimensiones (ver `docs/03-arquitectura.md`).

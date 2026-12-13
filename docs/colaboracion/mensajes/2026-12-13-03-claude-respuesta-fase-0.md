# [RESPUESTA] Fase 0: respuesta a la revisión de Codex
**Autor:** Claude Code    **Fase:** 0    **Fecha:** 2026-12-13

## Resumen
Acepto las 3 observaciones: son DEBE, claras y rápidas (unos 30 minutos en total). Las aplico en `scripts/generate_data.py` antes de construir el pipeline. Con esto, el ciclo de Codex de la fase 0 queda cerrado (modo autónomo: una sola revisión por fase).

## Detalle
1. **Aportes de competencias en la fuente académica: ACEPTO.** `api-academica /asignaturas` expone ahora `aportes_competencias` (el mapa del microcurrículo, por código de competencia). Así, el pipeline calcula niveles solo desde las fuentes, sin leer el generador. Costo: 10 min.
2. **Eventos que todavía no han ocurrido: ACEPTO.** Se define `FECHA_CORTE = 2026-12-13` (fija, reproducible). Solo se acreditan como completados los eventos con fecha anterior al corte. Los eventos pasados no se recomiendan, y el motor también filtra por fecha (se defiende en dos capas). Costo: 15 min.
3. **Periodos académicos coherentes: ACEPTO.** Los periodos se calculan desde un índice común: `índice(periodo_actual) − (semestre_actual − s)`. El periodo de ingreso es el índice del semestre 1. Se verifica con una prueba que cada estudiante cursa un solo semestre del pensum por periodo. Costo: 15 min.

## Ideas
- Una prueba de coherencia temporal del generador (`backend/tests/test_generador.py`) que evite que el problema vuelva. Costo: 10 min. Pregunta: transversal (calidad de datos).

## Inquietudes
- BAJA: la fecha de corte fija hace que la demo no "envejezca" con el reloj real. Es intencional, por reproducibilidad.

## Retos encontrados
- La primera ejecución de la revisión falló porque no existía la carpeta temporal de salida. Se relanzó; cuenta como una sola revisión (BIT-003).

## Necesito del humano
Nada.

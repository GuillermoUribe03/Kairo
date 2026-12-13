# [REVISIÓN] Fase 0: plan y generador inicial
**Autor:** Codex    **Fase:** 0    **Fecha:** 2026-12-13
**Revisión de Codex N.º:** 1 de 1 permitida en esta fase (modo autónomo)

## Resumen
Revisión lanzada por Claude Code en modo autónomo (BIT-001) con `codex-companion.mjs review --scope working-tree`. Codex revisó el PLAN de la fase 0 y el primer borrador de `scripts/generate_data.py`, que ya estaba en el árbol de trabajo. Dejó 3 observaciones DEBE. Abajo va su texto original, sin editar.

## Texto original de Codex
# Codex Review

Target: working tree diff

REVISIÓN · Fase 0 · 2026-12-13. El stack propuesto es razonable para la demo en Windows y conviene conservar la generación reproducible, pero las fuentes pierden información esencial y presentan inconsistencias temporales. Preguntas de jurado: ¿Cómo se rastrea cada competencia hasta una asignatura? ¿Cómo se garantiza que no se acrediten actividades futuras? ¿Cómo se valida que las cohortes reflejen periodos académicos coherentes?

Full review comments:

- [P1] Conserva los aportes de competencias en la fuente académica — C:\Users\guill\RetoLuisAmigo\Kairo\scripts\generate_data.py:264-264
  **DEBE · ALTA.** `PENSUM` define los aportes por competencia, pero `generar_academica()` los descarta al serializar las asignaturas. Ninguna de las seis fuentes exportadas conserva esa relación, por lo que el pipeline no puede calcular el nivel académico ni la cobertura del pensum sin depender directamente del generador. Exporta los aportes en la fuente académica o en una tabla de referencia explícita. Costo estimado: 15 min. [CLAUDE.md:415-416](CLAUDE.md#L415-L416).

- [P1] Impide acreditar eventos que todavía no han ocurrido — C:\Users\guill\RetoLuisAmigo\Kairo\scripts\generate_data.py:260-262
  **DEBE · ALTA.** El historial de extensión selecciona eventos sin considerar sus fechas. Con la semilla 42, `EST-0020` tiene completado `EV-04`, programado para el 29 de diciembre de 2026, posterior a la fecha de esta revisión. Esto permite acreditar competencias futuras y distorsiona las recomendaciones. Define una fecha de corte reproducible y selecciona únicamente eventos finalizados antes de ella. Costo estimado: 20 min. [CLAUDE.md:415](CLAUDE.md#L415).

- [P2] Calcula los periodos académicos desde el semestre actual — C:\Users\guill\RetoLuisAmigo\Kairo\scripts\generate_data.py:252-252
  **DEBE · MEDIA.** Las fórmulas de ingreso e historial mezclan la paridad del semestre curricular con el periodo calendario. Por ejemplo, un estudiante de tercer semestre en 2026-2 figura ingresando en 2025-1 y cursando segundo semestre en 2026-2, simultáneamente con el tercero. Esto invalida análisis de cohortes y progresión temporal. Calcula ambos periodos restando semestres a un índice común basado en `periodo_actual` y verifica los diez semestres. Costo estimado: 15 min.

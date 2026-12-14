# Tablero
**Fase actual:** cierre del modo autónomo (fases 0 a 9 construidas)    **Tiempo usado / disponible:** ~9 h (estimado) / 8-10 h
**Modo:** autónomo (ver BIT-001)
**Revisiones de Codex:** fase 0: 1/1 · fases 1 a 5: 1/1 · fases 7 a 9: 1/1 (cupo cerrado)

## En curso
- Nada. Esperando al humano (ver [REPORTE-PARA-EL-HUMANO.md](REPORTE-PARA-EL-HUMANO.md)).

## Hecho
- [x] Fase 0: PLAN, ADR-0001 a 0003, revisión de Codex y respuesta ([01](mensajes/2026-12-13-01-claude-plan-fase-0.md), [02](mensajes/2026-12-13-02-codex-revision-fase-0.md), [03](mensajes/2026-12-13-03-claude-respuesta-fase-0.md))
- [x] Fase 1: `run.py`, CI, Pages, Docker, README (`be8894b`)
- [x] Fase 2: generador reproducible y 6 APIs simuladas (`78fc691`)
- [x] Fase 3: pipeline, estrella en SQLite, calidad y linaje (`78fc691`, ADR-0004, ADR-0006)
- [x] Fase 4: motor con estrategias por etapa (`78fc691`, ADR-0005)
- [x] Fase 5: API por rol con OpenAPI (`78fc691`)
- [x] ENTREGA fases 1 a 5, revisión de Codex y correcciones ([04](mensajes/2026-12-13-04-claude-entrega-fases-1-a-5.md), [05](mensajes/2026-12-13-05-codex-revision-fases-1-a-5.md), [06](mensajes/2026-12-13-06-claude-respuesta-fases-1-a-5.md), `e8d2035`, `08a8b72`)
- [x] Fase 6: frontend con 6 vistas, responsive y accesible (ADR-0007)
- [x] Fase 7: CSV para Power BI, guía de 30 min y tablero alternativo (`analytics/powerbi/README.md`)
- [x] Fase 8: docs 01 a 09 y guion de sustentación (`3c4b200`, `eee8c1b`)
- [x] Fase 9: verificación desde un clon limpio, demo estática y revisión de Codex del cierre ([07](mensajes/2026-12-13-07-codex-revision-fases-7-a-9.md), [08](mensajes/2026-12-13-08-claude-respuesta-fases-7-a-9.md))

## Bloqueos
- Ninguno técnico. Push y despliegue a GitHub Pages esperan al humano (el modo autónomo no publica).

## Decisiones pendientes del humano
- [decisiones-pendientes.md](decisiones-pendientes.md): DP-01 a DP-04 (confirmar ADR provisionales); DP-05 resuelta.
- Preguntas de la sección 4 del reporte.

## Recortes de alcance acordados (provisionales)
- Power BI: el proyecto `.pbip` ya está armado y probado (BIT-020); publicarlo es opcional.
- Agrupamiento de estudiantes y notebook de evaluación de recomendaciones: a la hoja de ruta.
- Docker no se prueba en CI.

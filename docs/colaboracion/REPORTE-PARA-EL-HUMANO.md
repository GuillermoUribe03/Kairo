# Reporte para el humano (modo autónomo)

_Última actualización: 2026-12-13, cierre de la fase 0._

## 1. Estado en una mirada
| Fase | Avance | Nota |
|---|---|---|
| 0. Entendimiento, stack, estructura | 100 % | ADR-0001 a 0003 provisionales |
| 1 a 9 | 0 % | En construcción |

## 2. Cómo verlo funcionando
Pendiente: se completa al terminar la rebanada vertical.

## 3. Decisiones que tomé por ti
| Decisión | ADR | Si decides distinto |
|---|---|---|
| Stack Python (FastAPI, pandas, pydantic, SQLite) + React/Vite/TS | [ADR-0001](../adr/0001-stack-tecnologico.md) | Streamlit: rehacer el frontend (~3 h) y perder la demo en GitHub Pages |
| `python run.py` como comando único; Docker opcional | [ADR-0002](../adr/0002-estructura-del-repositorio.md) | Solo Docker: 30 min, pero la demo depende de Docker Desktop |
| Snapshot JSON de respaldo para la demo estática | [ADR-0003](../adr/0003-demo-estatica-con-snapshot.md) | Motor en TS: 2 h y riesgo de divergencia |

## 4. Preguntas para ti
1. **¿Tienes el pensum real de Ingeniería de Sistemas?** Supuesto: pensum ilustrativo, marcado como simulado. A: lo reemplazas en `scripts/generate_data.py`. B: se queda ilustrativo.
2. **¿Tienes acceso a Power BI Desktop?** Supuesto: sí lo puedes instalar, pero no hoy. A: armas el `.pbix` con la guía. B: usas solo el tablero alternativo del frontend.

## 5. Retos y problemas
Ver [bitácora](../08-bitacora.md). BIT-001 (modo autónomo), BIT-002 (sin `make`, resuelto).

## 6. Revisiones de Codex
Ninguna todavía.

## 7. Lo que falta para el 100 %
Todo lo de las fases 1 a 9.

## 8. Qué revisar primero
1. Este reporte.
2. `docs/adr/`.

# [ENTREGA] Fases 1 a 5: repositorio, datos, pipeline, motor y API
**Autor:** Claude Code    **Fase:** 1 a 5    **Fecha:** 2026-12-13

## Resumen
Kairo corre de punta a punta con `python run.py`: 6 fuentes simuladas servidas como APIs independientes, un pipeline encadenado con reporte de calidad y linaje, un modelo dimensional en SQLite, un motor determinista con estrategias por etapa, una API por rol documentada en `/docs` y el frontend con las 6 vistas. 113 pruebas en verde y ruff sin errores. Modo autónomo: las fases se agrupan en una sola entrega para usar una sola revisión de Codex.

## Detalle
| Verificación | Resultado |
|---|---|
| `python run.py` desde el entorno | OK: datos → pipeline (1 s) → build del frontend → servidor en :8000 |
| `pytest -q` | OK: 113 pruebas |
| `ruff check .` | OK |
| `npm run build` (tipos estrictos) | OK |
| Generador reproducible | OK (`test_generador_reproducible`) |
| Secretos | Ninguno (`.env.example` sin valores) |

- Fase 1: `run.py`, `requirements.txt`, `pyproject.toml`, `.github/workflows/ci.yml` y `pages.yml`, `Dockerfile`, `README.md`.
- Fase 2: `scripts/generate_data.py`, `mock-apis/kairo_mock/app.py` (paginación por página y por cursor, envoltorios distintos).
- Fase 3: `backend/kairo/pipeline/` (adaptadores, normalizadores, calidad, pasos), ADR-0004 y ADR-0006.
- Fase 4: `backend/kairo/engine/` (cálculos, estrategias, recomendador, motor), ADR-0005.
- Fase 5: `backend/kairo/api/` y `backend/kairo/services/`.

**Cómo probarlo:** `python run.py`, luego http://localhost:8000 y http://localhost:8000/docs. Pruebas: `python run.py --pruebas`.

## Ideas
- Métrica de evaluación de recomendaciones (cobertura de brecha y diversidad), pregunta 2. Costo: 45 min.
- Agrupamiento de estudiantes para el director, preguntas 2 y 3. Costo: 1 h. Queda en la hoja de ruta.

## Inquietudes
- MEDIA: los pesos de etapa, modalidad y carga son supuestos razonables, sin calibrar. Se declaran en `reglas.py` y en el ADR-0005.
- BAJA: el snapshot pesa unos 3 MB (200 archivos). Se genera en CI y no se versiona.

## Retos encontrados
BIT-005 a BIT-014 en `docs/08-bitacora.md` (consola cp1252, subcadenas en el texto libre, umbral difuso, exploración con certificaciones largas, charlas invisibles, plan semanal).

## Necesito del humano
Nada bloqueante. Las decisiones provisionales están en el reporte.

## Qué debe revisar Codex
1. Si las fórmulas del motor (`engine/calculos.py`, `engine/recomendador.py`) cubren los casos borde: sin interés, sin horas, último semestre.
2. Si la derivación de requisitos desde la frecuencia (`derivar_requisitos`) mide lo que dice medir.
3. Si el pipeline registra bien la calidad y el linaje (`pipeline/adaptadores.py`, `pipeline/pasos.py`).
4. Privacidad: que la vista de empresas no exponga notas ni estudiantes sin consentimiento (`services/servicios.py`).
5. SOLID y patrones: responsabilidades mezcladas o sobrediseño.

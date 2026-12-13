# ADR-0002: Estructura del repositorio y ejecución con un solo comando

- **Estado:** Aceptado provisional (modo autónomo)
- **Fecha:** 2026-12-13    **Fase:** 0
- **Aprobado por el humano:** Pendiente
- **Pregunta del reto relacionada (B4):** transversal

## Contexto
CLAUDE.md sugiere un monorepo con `backend/`, `frontend/`, `mock-apis/`, `data/`, `analytics/` y `docs/`, y un comando único (`docker compose up` o `make run`). El computador del humano es Windows y no tiene `make`; el comando debe funcionar sin Docker.

## Opciones consideradas
### Opción A: Monorepo + `python run.py` (orquestador en Python) y Docker opcional
- Pros: funciona igual en Windows, macOS y Linux; Python ya está instalado; un solo proceso sirve API, APIs simuladas y el frontend compilado en un puerto (`http://localhost:8000`).
- Contras: un script propio que mantener.
- Costo: 30 min.
### Opción B: `docker compose up` como única vía
- Pros: entorno idéntico en cualquier máquina.
- Contras: exige Docker Desktop encendido; construir imágenes es lento en la demo; si Docker falla, no hay plan B.
- Costo: 30 min, más riesgo en la demo.
### Opción C: scripts de npm (`npm run kairo`)
- Pros: familiar para frontend.
- Contras: orquestar Python desde npm en Windows es frágil (rutas, venv).

## Decisión
Opción A. `python run.py` crea el entorno virtual si falta, instala dependencias, genera los datos, corre el pipeline, compila el frontend (si hay Node) y levanta todo en `http://localhost:8000`. `docker compose up` queda como alternativa.

Estructura:
```
run.py                     Orquestador: un solo comando
backend/kairo/             Paquete principal (dominio, motor, pipeline, repositorios, servicios, API)
backend/tests/             Pruebas con pytest
mock-apis/kairo_mock/      APIs simuladas (una sub-app FastAPI por fuente)
scripts/generate_data.py   Generador reproducible (semilla fija)
data/sources/              Datos crudos simulados (con problemas de calidad a propósito)
data/warehouse/            SQLite del modelo dimensional (no se versiona)
analytics/powerbi/         Exportaciones CSV para Power BI + guía
frontend/                  React + Vite + TypeScript; snapshot JSON en public/snapshot
docs/                      Documentación B9, ADR, colaboración
```

## Consecuencias
- Las APIs simuladas se montan como sub-aplicaciones independientes (`/mock/api-academica`, …): cada una tiene su propio formato y su propio OpenAPI. El pipeline las consume por HTTP con `httpx`, igual que consumiría servicios reales.
- Un solo puerto simplifica la demo y evita problemas de CORS.

## Cómo explicarlo al jurado
"Todo corre con `python run.py`, sin Docker ni make, porque la demo debe funcionar en cualquier portátil Windows. Las fuentes simuladas son servicios separados que el pipeline consume por HTTP, como en la universidad real."

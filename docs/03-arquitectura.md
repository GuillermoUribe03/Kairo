# 03. Arquitectura

## Vista general

```mermaid
flowchart TB
  subgraph F["Fuentes simuladas (mock-apis/kairo_mock, una sub-app FastAPI por fuente)"]
    A["api-academica<br/>pensum, historial (paginado)"]
    B["api-encuestas<br/>intereses y disponibilidad"]
    C["api-oferta-formativa<br/>cursos, certificaciones"]
    D["api-eventos<br/>charlas, mentorías, retos"]
    E["api-mercado-laboral<br/>ofertas (paginado, inglés)"]
    T["taxonomia-competencias<br/>referencia"]
  end
  G["scripts/generate_data.py<br/>semilla 42"] --> F
  subgraph P["Pipeline ETL (backend/kairo/pipeline)"]
    P1[Extraer] --> P2[Transformar<br/>Adapter por fuente] --> P3[Integrar] --> P4[Requisitos de perfil] --> P5[Cargar] --> P6[Hechos analíticos]
  end
  F -->|HTTP| P1
  P5 --> W[("SQLite<br/>modelo dimensional<br/>+ calidad + linaje")]
  P6 --> W
  W --> R["Repositorio<br/>(Repository)"]
  R --> M["Motor Kairo<br/>cálculos + Strategy por etapa"]
  M --> S["Servicios por rol<br/>(Facade)"]
  S --> API["API FastAPI /api<br/>OpenAPI en /docs"]
  S --> X["Exportación"]
  X --> CSV["analytics/powerbi/datos/*.csv"]
  X --> SN["frontend/public/snapshot/*.json"]
  API --> UI["Frontend React + Vite"]
  SN -.respaldo.-> UI
  CSV --> PBI["Power BI Desktop<br/>(guía)"]
```

## Componentes

| Componente | Ruta | Responsabilidad |
|---|---|---|
| Generador | `scripts/generate_data.py` | Crea las 6 fuentes con semilla fija y **problemas de calidad a propósito** |
| Fuentes simuladas | `mock-apis/kairo_mock/app.py` | Sirve cada fuente con su propio formato, envoltorio y paginación |
| Dominio | `backend/kairo/domain/` | Modelos inmutables (`dataclass(frozen=True)`) y **reglas** del negocio en un solo archivo |
| Pipeline | `backend/kairo/pipeline/` | Adaptadores, normalizadores, reporte de calidad y pasos encadenados |
| Motor | `backend/kairo/engine/` | Niveles, afinidad, brecha, estrategias por etapa y recomendador |
| Repositorio | `backend/kairo/repositories/` | Lee SQLite y entrega objetos de dominio; el motor no sabe de SQL |
| Servicios | `backend/kairo/services/` | Una fachada por rol: arma lo que cada vista necesita y aplica la privacidad |
| API | `backend/kairo/api/` | Endpoints delgados con inyección de dependencias (`Depends`) |
| Exportación | `backend/kairo/export/` | CSV para Power BI y snapshot JSON con los **mismos** servicios de la API |
| Frontend | `frontend/` | React 18 + Vite + TypeScript, 6 vistas, componentes y gráficas propias |
| Orquestador | `run.py` | Un solo comando: entorno, datos, pipeline, build y servidor |

## Flujo de datos

1. `generate_data.py` escribe `data/sources/*.json` (versionado: es la "realidad" simulada).
2. Las fuentes se sirven como APIs en `/mock/<fuente>`; el pipeline las consume **por HTTP** (en proceso con `TestClient`, o contra un servidor real si se define `MOCK_BASE_URL`).
3. Cada **adaptador** valida el formato crudo con pydantic, normaliza y registra cada corrección en el reporte de calidad.
4. El pipeline integra las fuentes, **deriva los requisitos de cada perfil** desde las ofertas y carga el modelo dimensional en `data/warehouse/kairo.db`, con las tablas `calidad_fuente`, `calidad_detalle` y `linaje`.
5. El paso de hechos analíticos corre el motor sobre los 200 estudiantes y guarda niveles, afinidades, brechas y recomendaciones (para el tablero y Power BI).
6. La API sirve las vistas por rol; la exportación genera los CSV y el snapshot.
7. El frontend consulta `/api`; si no responde, usa el snapshot (la demo en GitHub Pages siempre funciona).

## Herramientas y por qué

| Herramienta | Por qué | Alternativa descartada |
|---|---|---|
| Python 3.11+ con FastAPI | Estándar en ciencia de datos; OpenAPI automático | Flask (sin tipado ni documentación automática) · ADR-0001 |
| pandas + pydantic | Limpieza tabular y validación de esquemas con mensajes claros | pandera (otra dependencia para lo mismo) · ADR-0004 |
| SQLite | Un archivo, sin servidor, lo lee Power BI vía CSV | DuckDB (mejor para analítica, pero no aporta con 5.000 filas) · ADR-0004 |
| React + Vite + TypeScript | Tipado de los contratos de la API, build estático para Pages | HTML/JS sin framework (difícil de mantener con 6 vistas) · ADR-0007 |
| Gráficas propias en CSS/SVG | 59 KB gzip en total; control de accesibilidad | ECharts/Plotly (300 KB a 1 MB) · ADR-0007 |
| `python run.py` | El equipo del humano es Windows y no tiene `make` | Makefile (BIT-002) · ADR-0002 |
| Docker Compose | Alternativa opcional reproducible | Obligatorio (barrera en la demo) · ADR-0002 |
| GitHub Actions | Pruebas + ruff en cada push; despliegue a Pages | |

## Modelo dimensional (constelación)

No es una estrella única sino una **constelación** (o esquema de galaxia): varias tablas de hechos (afinidad, brecha, nivel, recomendación, requerimiento, historial, actividad completada) que **comparten** las dimensiones de estudiante, competencia, perfil, actividad y asignatura. Por eso un filtro por perfil o semestre aplica a todos los hechos a la vez. Además hay tablas puente (aportes a competencias), dos ramas de copo de nieve para ESCO (`dim_competencia_esco`, `dim_perfil_esco`), agregados para gráficas puntuales (`agg_*`) y tablas de gobierno del dato sin relaciones (`calidad_*`, `linaje`).

```mermaid
erDiagram
  dim_estudiante ||--o{ fact_historial : cursa
  dim_asignatura ||--o{ fact_historial : en
  dim_estudiante ||--o{ fact_actividad_completada : completa
  dim_actividad ||--o{ fact_actividad_completada : es
  dim_estudiante ||--o{ fact_nivel_competencia : tiene
  dim_competencia ||--o{ fact_nivel_competencia : de
  dim_estudiante ||--o{ fact_afinidad : tiene
  dim_perfil ||--o{ fact_afinidad : con
  dim_estudiante ||--o{ fact_recomendacion : recibe
  dim_actividad ||--o{ fact_recomendacion : sugerida
  dim_estudiante ||--o{ fact_brecha : tiene
  dim_perfil ||--o{ fact_requerimiento_perfil : exige
  dim_competencia ||--o{ fact_requerimiento_perfil : de
  dim_asignatura ||--o{ puente_asignatura_competencia : aporta
  dim_actividad ||--o{ puente_actividad_competencia : aporta
  dim_oferta_laboral ||--o{ puente_oferta_competencia : pide
```

El diccionario de datos completo está en [05-datos-y-fuentes.md](05-datos-y-fuentes.md).

## API (OpenAPI en `/docs`)

| Método y ruta | Rol | Devuelve |
|---|---|---|
| `GET /api/salud` | Todos | Estado y fecha de corte |
| `GET /api/estudiantes` | Estudiante | Lista de seudónimos con semestre e interés |
| `GET /api/estudiantes/{id}/ruta?horas=` | Estudiante | Ruta completa; `horas` simula otra disponibilidad (0 a 60) |
| `GET /api/director/resumen` | Director | Cobertura, mercado vs. programa, brechas, intereses, disponibilidad, demanda, apoyo |
| `GET /api/empresas/resumen` | Empresas | Talento con consentimiento (sin notas) y ofertas |
| `GET /api/academias/resumen` | Academias | Demanda proyectada y oportunidades |
| `GET /api/expertos/resumen` | Expertos | Interés proyectado por evento y temas sugeridos |
| `GET /api/admin/resumen` | Admin | Calidad, reglas aplicadas, linaje y tablas |
| `GET /mock/<fuente>/...` | Pipeline | Fuentes simuladas |

## Despliegue

- **Local:** `python run.py` → http://localhost:8000 (API + frontend + fuentes).
- **Docker:** `docker compose up --build`.
- **GitHub Pages:** `.github/workflows/pages.yml` corre el pipeline, genera el snapshot y publica el frontend en modo `pages` (sin backend). **No se ha publicado**: el humano decide cuándo hacer push.

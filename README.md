# Kairo

**El momento justo para tu futuro profesional.**

Kairo ayuda a cada estudiante a ver su trayectoria completa: su progreso en el pensum, las competencias que ya tiene, qué tan cerca está de los perfiles que pide la industria y qué hacer ahora (charlas, cursos, certificaciones, diplomados o retos), según su etapa y el tiempo que de verdad tiene.

Es la propuesta para el reto técnico de la **Unidad de Estrategia del Dato y Analítica de la Universidad Católica Luis Amigó**.

**Demo en línea:** https://guillermouribe03.github.io/Kairo/ (versión estática con datos precalculados; el simulador de horas necesita correrlo en local).

> Desarrollado con ayuda de herramientas de inteligencia artificial: ver [Desarrollo con asistencia de inteligencia artificial](#desarrollo-con-asistencia-de-inteligencia-artificial).

> **Todos los datos son simulados.** No hay personas, notas ni empresas reales. Los nombres de certificaciones son públicos y sus duraciones son aproximadas. El pensum de Ingeniería de Sistemas es ilustrativo.

## Cómo correrlo (un solo comando)

Requisitos: **Python 3.11+**. Node 18+ es opcional (sin Node se sirve el frontend compilado si existe; la API funciona siempre).

```bash
python run.py
```

El comando crea el entorno virtual, instala dependencias, genera los datos simulados, corre el pipeline, compila el frontend y abre **http://localhost:8000**.

| Qué | Dónde |
|---|---|
| Aplicación | http://localhost:8000 |
| API documentada (OpenAPI) | http://localhost:8000/docs |
| Fuentes simuladas (una API por fuente) | http://localhost:8000/mock |

Otros comandos:

```bash
python run.py --solo-pipeline   # datos + pipeline + exportaciones, sin servidor
python run.py --pruebas         # pytest + ruff
docker compose up --build       # alternativa con Docker
```

## Recorrido de 3 minutos

1. **Inicio:** el origen del nombre (*chronos* y *kairós*) y las tres ideas de Kairo.
2. **Estudiante EST-0003** (semestre 4, trabaja): etapa de exploración, mapa de perfiles y un plan con mentorías y cursos cortos que cabe en sus 10 h/semana. Abre "Cómo se calculó" en una sugerencia.
3. **Estudiante EST-0010** (semestre 6, datos): afinidad con su perfil, brecha y certificaciones que la cierran. Mueve el simulador de horas.
4. **Estudiante EST-0049:** pasó de cloud a datos; "Lo que ya ganaste se transfiere".
5. **Director:** cobertura del pensum frente a la industria, intereses por semestre, disponibilidad y estudiantes que necesitan apoyo.
6. **Empresas:** talento por competencias, solo con consentimiento y sin notas.
7. **Admin:** calidad de cada fuente, reglas aplicadas y linaje.

## Cómo funciona

```mermaid
flowchart LR
  subgraph Fuentes simuladas
    A[api-academica] & B[api-encuestas] & C[api-oferta-formativa] & D[api-eventos] & E[api-mercado-laboral] & T[taxonomia-competencias]
  end
  A & B & C & D & E & T --> P[Pipeline ETL<br/>adaptadores + calidad]
  P --> W[(SQLite<br/>modelo dimensional)]
  W --> M[Motor de competencias<br/>y recomendación]
  M --> API[API FastAPI por rol]
  API --> UI[Frontend React]
  W --> PBI[CSV para Power BI]
  M --> S[Snapshot JSON<br/>demo estática]
  S --> UI
```

- **Modelo común de 12 competencias** (escala 0 a 3) para asignaturas, actividades y perfiles.
- **Los perfiles los define el mercado:** el nivel que exige cada perfil sale de la frecuencia de cada habilidad en 152 ofertas laborales.
- **Fórmulas explicables:** `afinidad = Σ mín(nivel, requerido) ÷ Σ requerido` y `puntaje = cierre de brecha × etapa × modalidad × carga`.

Detalle en [docs/07-logica-y-criterios.md](docs/07-logica-y-criterios.md).

## Documentación

| Documento | Contenido |
|---|---|
| [01-problema](docs/01-problema.md) | Contexto, preguntas guía y problemas identificados |
| [02-solucion](docs/02-solucion.md) | Planteamiento, etapas, actores y trazabilidad pregunta → funcionalidad |
| [03-arquitectura](docs/03-arquitectura.md) | Componentes, flujo de datos y herramientas |
| [04-patrones](docs/04-patrones.md) | Patrones de diseño y SOLID: dónde y por qué |
| [05-datos-y-fuentes](docs/05-datos-y-fuentes.md) | Fuentes, diccionario de datos, calidad y privacidad |
| [06-ux-ui](docs/06-ux-ui.md) | Usuarios, flujos y decisiones de diseño |
| [07-logica-y-criterios](docs/07-logica-y-criterios.md) | Fórmulas con ejemplos calculados paso a paso |
| [08-bitacora](docs/08-bitacora.md) | Retos encontrados y cómo se resolvieron |
| [09-hoja-de-ruta](docs/09-hoja-de-ruta.md) | Fases futuras |
| [adr/](docs/adr/README.md) | Decisiones de arquitectura con alternativas descartadas |
| [analytics/powerbi](analytics/powerbi/README.md) | Exportaciones y guía del tablero en Power BI |

## Estructura

```
run.py                     Un solo comando
backend/kairo/             Dominio, motor, pipeline, repositorio, servicios y API
backend/tests/             Pruebas (pytest)
mock-apis/kairo_mock/      Fuentes simuladas (una sub-app FastAPI por fuente)
scripts/generate_data.py   Generador reproducible (semilla 42)
data/sources/              Datos crudos simulados, con problemas de calidad a propósito
analytics/powerbi/         CSV del modelo dimensional y guía de Power BI
frontend/                  React + Vite + TypeScript
docs/                      Documentación, ADR y colaboración entre agentes
```

## Desarrollo con asistencia de inteligencia artificial

Este proyecto se desarrolló **con ayuda y asistencia de herramientas de inteligencia artificial**, que apoyaron la construcción de la aplicación bajo la dirección de su autor:

- **Claude Code (Anthropic)** escribió buena parte del código, las pruebas y la documentación a partir del planteamiento, las instrucciones y las decisiones del autor.
- **Codex (OpenAI)** actuó como revisor crítico: leyó planes y entregas, señaló riesgos y propuso correcciones, sin escribir código.
- **El autor** definió el problema, el enfoque y el alcance, tomó y aprobó las decisiones, revisó los resultados y es quien sustenta el proyecto.

El proceso es trazable: los planes, las revisiones y las respuestas están en [docs/colaboracion/](docs/colaboracion/), las decisiones en [docs/adr/](docs/adr/) y los problemas encontrados en la [bitácora](docs/08-bitacora.md). Las reglas de trabajo entre el autor y los agentes están en [CLAUDE.md](CLAUDE.md).

La IA se usó para **construir** la aplicación, no dentro de ella: el motor de recomendación de Kairo es determinista y explicable, sin modelos de caja negra ([docs/07-logica-y-criterios.md](docs/07-logica-y-criterios.md)).

## Privacidad

IDs seudonimizados, sin nombres. Las empresas solo ven estudiantes que dieron su consentimiento, y solo sus competencias y logros, nunca notas. El diseño sigue la Ley 1581 de 2012 (Habeas Data). Ver [docs/05-datos-y-fuentes.md](docs/05-datos-y-fuentes.md#privacidad).

## Licencia

[MIT](LICENSE).

# 02. La solución: Kairo

**Kairo: el momento justo para tu futuro profesional.**

## El nombre

En griego antiguo había dos palabras para el tiempo:

- ***Chronos***: el tiempo que pasa, medible. Son los semestres.
- ***Kairós***: el momento oportuno para actuar.

Kairo ayuda a cada estudiante a encontrar **su momento** para cada paso: **explorar** en los primeros semestres, **consolidar** después, y siempre según el tiempo que de verdad tiene. El nombre resume las dos ideas centrales de la lógica: las **etapas** (cuándo) y la **carga** (cuánto).

## Idea central: un lenguaje común de competencias

Kairo describe en el mismo lenguaje (12 competencias, escala 0 a 3):

1. lo que aporta cada **asignatura** del pensum,
2. lo que aporta cada **actividad complementaria** (charla, mentoría, curso, certificación, diplomado, reto),
3. lo que exige cada **perfil profesional**, derivado de las **ofertas laborales** (no fijado a mano).

Con eso calcula cuánto avanzó un estudiante hacia cada perfil (**afinidad**), qué le falta (**brecha**) y qué actividad la cierra mejor, cabiendo en su tiempo (**recomendación explicada**).

| Competencias | |
|---|---|
| Programación · Bases de datos · Estadística y análisis · Machine learning | Desarrollo web · Redes · Seguridad · Nube |
| Ingeniería de software y ágil · Visualización y BI · Comunicación · Gestión de proyectos | |

Perfiles: **analista o científico de datos**, **desarrollador de software**, **especialista en ciberseguridad** e **ingeniero cloud y DevOps**.

## Dos etapas

| | Exploración (semestres 1 a 4) | Consolidación (semestre 5 en adelante) |
|---|---|---|
| Objetivo | Descubrir qué perfil le gusta | Cerrar la brecha con el perfil elegido |
| Qué se recomienda | Charlas y mentorías con expertos, cursos cortos (≤ 40 h) | Certificaciones, diplomados, retos con empresas |
| Cómo se mide el aporte | Promedio de lo que sube la afinidad con **todos** los perfiles | Lo que sube la afinidad con **su** perfil |
| Garantías | 2 cupos reservados para encuentros con expertos; variedad de perfiles | Si no declaró interés, se infiere su perfil más afín y se le dice |
| Desde el semestre 8 | | Perfil profesional exportable y ofertas compatibles |

## Actores y vistas

| Actor | Pregunta que responde su vista (primera pantalla) | Vista |
|---|---|---|
| **Estudiante** | ¿Qué tan cerca estoy de mi perfil y qué hago ahora? | Mi ruta |
| **Director de programa** | ¿Qué cubre el pensum frente a la industria, qué oferta abrir y a quién apoyar? | Tablero del programa (+ guía de Power BI) |
| **Empresas y reclutadores** | ¿Qué estudiantes tienen las competencias que busco? | Talento por competencias |
| **Academias y aliados** | ¿Qué de mi catálogo tiene demanda y qué competencias no tienen oferta? | Catálogo y demanda |
| **Expertos** | ¿Qué interés generan mis charlas, mentorías y retos? | Mi oferta como experto |
| **Unidad de Analítica** | ¿Qué tan confiables son los datos y de dónde viene cada uno? | Panel de datos |

## Trazabilidad: pregunta del reto → funcionalidad

| Pregunta | Funcionalidad | Dónde está |
|---|---|---|
| **P1.** Industria → formación | Requisitos de perfil derivados de 152 ofertas laborales | `engine/calculos.py: derivar_requisitos` · ADR-0005 |
| | Normalización de habilidades del mercado ("Python 3", "programación en Python" → Programación) | `pipeline/normalizadores.py` · ADR-0006 |
| | Cobertura del pensum por perfil y "lo que pide el mercado frente a lo que forma el programa" | Vista Director · `ServicioDirector` |
| | Competencias con brecha y poca oferta (qué curso abrir) y demanda proyectada del catálogo | Vista Academias · Vista Director |
| **P2.** Descubrir y consolidar | Etapas con estrategias distintas (exploración diversa, consolidación enfocada) | `engine/estrategias.py` (Strategy) |
| | Mapa de perfiles con afinidad; encuentros con expertos reservados | Vista Estudiante |
| | Brecha del perfil objetivo y actividades que la cierran | Vista Estudiante |
| | Intereses por semestre (cuántos siguen sin definir perfil) | Vista Director |
| **P3.** Carga para cualquier estudiante | Ajuste de carga: lo que no cabe baja y se sugiere al intersemestral | `recomendador.py: ajuste_carga` |
| | Ajuste de modalidad para quien trabaja o tiene hogar a cargo | `recomendador.py: ajuste_modalidad` |
| | Plan semanal que no supera las horas disponibles; simulador "¿y si tuviera más tiempo?" | Vista Estudiante |
| | Disponibilidad de los estudiantes y lista de apoyo prioritario | Vista Director |
| **P4.** Cambio de interés | Transferencia: competencias ganadas que sirven en el nuevo perfil y % del camino | `motor.py: transferencia` · Vista Estudiante |
| **P5.** Potenciar a quienes terminan | Perfil profesional exportable (semestre 8+), sin notas | `motor.py: perfil_profesional` |
| | Ofertas compatibles y qué le falta para cada una | Vista Estudiante |
| | Talento por competencias, solo con consentimiento | Vista Empresas |
| | Retos propuestos por empresas y expertos | Vistas Empresas y Expertos |
| Transversal | Reporte de calidad por fuente, reglas aplicadas y linaje | Vista Admin · ADR-0004 |
| Transversal | Exportación del modelo dimensional a Power BI | `analytics/powerbi/` |

## Qué no hace (a propósito)

- No reemplaza la lógica explicable con un modelo de caja negra: cada sugerencia dice **por qué**.
- No decide por el estudiante: sugiere y explica; el estudiante elige.
- No muestra notas a nadie fuera del estudiante.

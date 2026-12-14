# 09. Hoja de ruta

Kairo es un prototipo funcional con datos simulados. Así llegaría a producción, por fases que entregan valor por sí solas.

## Fase 1: datos reales de un programa piloto (2 a 3 meses)

| Qué | Cómo | Qué cambia en Kairo |
|---|---|---|
| Pensum y historial reales de Ingeniería de Sistemas | Nuevo adaptador contra el sistema académico (lectura, con datos seudonimizados en origen) | Un `Adaptador` nuevo; el motor no cambia (principio abierto/cerrado) |
| Aportes de cada asignatura a las competencias | Taller con docentes: cada uno etiqueta su programa de curso con la escala 0 a 3 | Se reemplaza `aportes_competencias` simulado |
| Encuesta de intereses y disponibilidad en el portal del estudiante | Formulario con **consentimiento informado** explícito (Ley 1581) | `api-encuestas` real |
| Catálogo de la Unidad de Extensión y aliados | Exportación del catálogo existente | `api-oferta-formativa` real |
| Autenticación institucional y roles | SSO institucional (Microsoft Entra ID) | Los servicios ya están separados por rol |

**Indicador de éxito:** % de estudiantes que consultan su ruta y % que inscriben al menos una actividad sugerida.

## Fase 2: agentes de IA para tareas puntuales (3 a 6 meses)

La IA **no reemplaza** el motor de reglas: lo alimenta y lo explica.

| Agente | Tarea | Control |
|---|---|---|
| Etiquetador de competencias | Lee programas de curso y descripciones de catálogos y propone su aporte a cada competencia | Un docente aprueba cada etiqueta |
| Lector de ofertas laborales | Lee ofertas públicas, extrae habilidades y las mapea a la taxonomía (resuelve K8s, ML, JS: BIT-008) | Lo que no mapea con confianza va a revisión humana |
| Asistente conversacional | Responde "¿qué hago para llegar a cloud?" **consultando el motor** (herramientas sobre la API de Kairo), no inventando | Cada respuesta cita la regla y los datos del motor |

También: normalización con *embeddings* como respaldo de la coincidencia difusa, y agrupamiento de estudiantes por intereses y disponibilidad para que el director diseñe la oferta por segmentos.

## Fase 3: institucionalizar (6 a 12 meses)

| Qué | Para qué |
|---|---|
| **Homologación** de certificaciones como electivas | Que la oferta complementaria cuente en el plan de estudios |
| **Power BI Embedded** con seguridad por filas (RLS) | Cada director ve solo su programa; requiere capacidad Embedded o Premium y una aplicación en Entra ID (ver `analytics/powerbi/README.md`) |
| **Seguimiento a egresados** | Validar qué rutas llevan a empleo y **calibrar los pesos** del motor con evidencia (hoy son supuestos declarados) |
| Más programas | La taxonomía y los perfiles se amplían por facultad |
| **ESCO completo** | Hoy cada competencia está enlazada con 1 o 2 conceptos ESCO (ADR-0008). El paso siguiente es importar ESCO y usar sus etiquetas alternativas en español como sinónimos al leer las ofertas laborales |
| Retos con empresas en la plataforma | Publicación, inscripción y evaluación de retos reales |
| Evaluación de las recomendaciones | Cobertura de brecha, diversidad y tasa de aceptación, con un notebook y un tablero de seguimiento |

## Mejoras técnicas pendientes del prototipo

| Mejora | Costo estimado |
|---|---|
| Probar el contenedor Docker en CI | 20 min |
| Pruebas de accesibilidad automáticas (axe) | 1 h |
| Pruebas de extremo a extremo del frontend (Playwright) | 2 h |
| Métrica de evaluación de recomendaciones con notebook | 45 min |
| Simular asignaturas repetidas en el generador (BIT-012) | 30 min |
| Migrar el almacén a DuckDB si crece el volumen | 1 h |

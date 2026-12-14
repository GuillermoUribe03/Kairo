# ADR-0008: Enlazar la taxonomía propia con ESCO (competencias y ocupaciones)

- **Estado:** Aceptado
- **Fecha:** 2026-12-14    **Fase:** 9
- **Aprobado por el humano:** Sí (2026-12-14)
- **Pregunta del reto relacionada (B4):** 1 (llevar las necesidades de la industria a la formación) y transversal (lenguaje común)

## Contexto
La taxonomía de Kairo (12 competencias y 4 perfiles) era propia y solo "inspirada en la estructura de ESCO", sin códigos oficiales. CLAUDE.md (B6) la describe como "basada en ESCO u O*NET", y la idea central del proyecto es un **lenguaje común** entre academia, industria y aliados. Un jurado de analítica preguntará de dónde salen las competencias.

ESCO (European Skills, Competences, Qualifications and Occupations) es la clasificación multilingüe de la Comisión Europea. Tiene etiquetas oficiales en español y una API pública.

## Opciones consideradas
### Opción A: Enlazar cada competencia y perfil con 1 o 2 conceptos ESCO verificados
- Pros: la taxonomía queda anclada a un estándar internacional; no cambia el motor, los cálculos ni los resultados; trazable (URI oficial de cada concepto).
- Contras: la correspondencia es aproximada (una competencia de Kairo agrupa varios conceptos ESCO más finos).
- Costo: 1 a 1,5 h.
### Opción B: Importar ESCO completo y mapear las ofertas contra sus miles de habilidades
- Pros: granularidad real; reutiliza las etiquetas alternativas de ESCO como sinónimos.
- Contras: varias horas; cambia el motor y el modelo de datos; 12 competencias se vuelven cientos, más difícil de explicar en la demo.
- Costo: 6 h o más.
### Opción C: Dejar la taxonomía propia sin enlace
- Pros: cero costo.
- Contras: la pregunta "¿las inventaron?" queda sin una respuesta sólida.

## Decisión
Opción A. Cada competencia se enlaza con 1 o 2 habilidades o conocimientos de ESCO y cada perfil con 1 o 2 ocupaciones (con su código, que empieza por el grupo ISCO-08). Los conceptos se buscaron y **se verificaron uno por uno contra la API oficial de ESCO v1.2.0** (`ec.europa.eu/esco/api`) el 2026-12-14; las etiquetas en español son las oficiales.

| Kairo | ESCO |
|---|---|
| Programación | programación informática |
| Bases de datos | base de datos · SQL |
| Estadística y análisis | estadística · realizar un análisis de datos |
| Machine learning | aprendizaje automático |
| Desarrollo web | programación web |
| Redes | ingeniería de redes · protocolos de comunicación de las TIC |
| Seguridad | ciberseguridad |
| Nube | tecnologías en la nube |
| Ingeniería de software y ágil | metodología ágil de desarrollo de software · DevOps |
| Visualización y BI | inteligencia empresarial · proporcionar presentaciones visuales de datos |
| Comunicación | comunicación |
| Gestión de proyectos | gestión de proyectos |
| Analista o científico de datos | científico de datos (2511.4) · analista de datos (2511.3) |
| Desarrollador de software | desarrollador de software (2512.4) |
| Especialista en ciberseguridad | administrador de seguridad de TIC (2529.6) · hacker ético (2529.4) |
| Ingeniero cloud y DevOps | ingeniero de sistemas en la nube (2512.1) · ingeniero de DevOps en la nube (2512.7) |

## Consecuencias
- El enlace vive en la fuente `taxonomia-competencias` (`scripts/generate_data.py`), pasa por el pipeline a `dim_competencia_esco` y `dim_perfil_esco`, y se exporta a Power BI.
- El panel de datos muestra la tabla de equivalencias con enlaces al portal de ESCO; el mapa de perfiles del estudiante muestra la ocupación ESCO de cada perfil.
- El motor **no** usa ESCO para calcular: los requisitos siguen saliendo de la frecuencia en las ofertas laborales (ADR-0005).
- La opción B queda en la hoja de ruta.

## Cómo explicarlo al jurado
"Las 12 competencias son nuestras para que la demo sea explicable, pero cada una está enlazada con su equivalente en ESCO, la clasificación europea de competencias y ocupaciones, y cada perfil con su ocupación oficial. Verifiqué cada código en la API de ESCO. Así el lenguaje común no es una etiqueta inventada: se puede conectar con portales de empleo y con otros sistemas que ya usan ESCO."

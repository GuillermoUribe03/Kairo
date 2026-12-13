# 01. El problema

## Contexto

La Unidad de Estrategia del Dato y Analítica de la Universidad Católica Luis Amigó plantea un reto: los estudiantes construyen su perfil profesional con el plan de estudios **y** con alternativas complementarias (electivas, cursos, diplomados, certificaciones, charlas, retos). Sin embargo:

- no les resulta sencillo **identificar** esas alternativas,
- no entienden **cómo se relacionan** con lo que ya cursaron,
- y no saben **cuáles aportan** al perfil que buscan.

La universidad quiere darles una **visión integral de su trayectoria**: su progreso, sus competencias, sus oportunidades de formación y los caminos posibles según sus intereses, aprovechando los datos y la tecnología.

## La causa de fondo

El plan de estudios cambia despacio, porque depende de los lineamientos del Ministerio de Educación y de los registros calificados. La industria cambia cada pocos meses. La oferta complementaria (aliados como Google, AWS, Microsoft o Cisco, expertos y retos de empresas) puede cerrar esa brecha, **si se conecta bien con cada estudiante**. Hoy esa conexión depende de que el estudiante busque por su cuenta.

## Preguntas guía del reto

| # | Pregunta |
|---|---|
| P1 | ¿Cómo llevar las necesidades y enfoques actuales de la industria a una formación académica que no puede actualizarse tan rápido? |
| P2 | ¿Qué necesita un estudiante de primeros semestres para descubrir un perfil que le guste, y qué necesita uno avanzado para conseguir y mantener un empleo de su interés? |
| P3 | ¿Cómo ajustar la carga para que **cualquier** estudiante pueda acceder, incluido quien estudia, trabaja y tiene responsabilidades de hogar? |
| P4 | Si el interés de un estudiante cambia, ¿cómo conectar lo que ya hizo en su línea anterior con la nueva? |
| P5 | ¿Cómo potenciar a quienes están terminando para que la industria se interese por ellos, y cómo apoyarlos en la búsqueda de prácticas o primer empleo? |

## Problemas identificados al inicio

| # | Problema | Consecuencia | Cómo lo aborda Kairo |
|---|---|---|---|
| 1 | La oferta complementaria está **dispersa** y no se relaciona con el perfil del estudiante | El estudiante elige al azar o no elige | Un catálogo único etiquetado con las mismas 12 competencias que el pensum |
| 2 | El pensum **no se puede actualizar** al ritmo de la industria | Brecha entre lo que forma el programa y lo que pide el mercado | Los requisitos de cada perfil se derivan de las ofertas laborales; la brecha se cierra con oferta complementaria |
| 3 | La **disponibilidad de tiempo** varía mucho entre estudiantes | Las recomendaciones "ideales" no son viables para quien trabaja | Ajuste de carga y de modalidad; plan que cabe en las horas reales |
| 4 | Los **cambios de interés** hacen que se pierda lo avanzado | Desmotivación y deserción | Vista de transferencia: qué competencias ya sirven en el nuevo perfil |
| 5 | Los egresados no tienen cómo **mostrar sus competencias** más allá del título | La industria no los encuentra | Perfil profesional exportable y vista de talento por competencias (con consentimiento) |
| 6 | **No existe un lenguaje común** entre academia, industria y aliados formativos | Cada actor describe lo mismo con palabras distintas | Modelo común de competencias y normalización de habilidades del mercado |

## Supuestos y límites de este prototipo

- **Todos los datos son simulados** y están marcados como tales: el pensum de Ingeniería de Sistemas es ilustrativo, los estudiantes son seudónimos y las ofertas laborales son ficticias. Los nombres de certificaciones son públicos y sus duraciones, aproximadas.
- No hay autenticación real ni integraciones con terceros (selector de rol para la demo).
- La fecha de corte de la demo es fija (**2026-12-13**), para que los resultados sean reproducibles.

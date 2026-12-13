# ADR-0003: Frontend con API en vivo y snapshot JSON de respaldo

- **Estado:** Aceptado provisional (modo autónomo)
- **Fecha:** 2026-12-13    **Fase:** 0
- **Aprobado por el humano:** Pendiente
- **Pregunta del reto relacionada (B4):** transversal

## Contexto
La demo no puede fallar en la sustentación. GitHub Pages solo sirve archivos estáticos: no puede ejecutar el motor en Python. CLAUDE.md (B8) pide un snapshot JSON precalculado como respaldo.

## Opciones consideradas
### Opción A: Cliente de datos con dos fuentes (API → snapshot)
- Pros: en local usa la API en vivo; en GitHub Pages o si la API se cae, lee `snapshot/*.json` generado por el mismo pipeline y el mismo motor, así que los resultados son idénticos.
- Contras: el snapshot debe regenerarse tras cambiar los datos (lo hace `run.py`).
- Costo: 30 min.
### Opción B: Reescribir el motor en TypeScript para que corra en el navegador
- Pros: interactividad total sin servidor.
- Contras: dos implementaciones de las fórmulas que pueden divergir; duplica las pruebas.
- Costo: 2 h y riesgo de inconsistencia.

## Decisión
Opción A. El motor vive en un solo lugar (Python, con pruebas). El snapshot guarda, por estudiante, la ruta completa con las recomendaciones y la transferencia hacia los cuatro perfiles, así que el cambio de interés también funciona sin servidor. La cabecera muestra si los datos vienen "en vivo" o del "snapshot".

## Consecuencias
- La demo pública funciona siempre; la API sigue siendo la fuente de verdad.
- No se pueden simular cambios arbitrarios (por ejemplo, otras horas disponibles) en modo snapshot; en modo API sí.

## Cómo explicarlo al jurado
"El motor existe una sola vez, en Python y con pruebas. La página pública lee una foto de sus resultados, así la demo nunca depende de un servidor; en local consulta la API en vivo."

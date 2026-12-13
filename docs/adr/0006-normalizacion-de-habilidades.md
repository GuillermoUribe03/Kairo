# ADR-0006: Normalización de habilidades del mercado con reglas, sinónimos y coincidencia difusa

- **Estado:** Aceptado provisional (modo autónomo)
- **Fecha:** 2026-12-13    **Fase:** 3
- **Aprobado por el humano:** Pendiente
- **Pregunta del reto relacionada (B4):** 1

## Contexto
Las ofertas escriben una misma habilidad de muchas formas ("Python 3", "programación en Python", "Pyhton", "PowerBI"). Sin normalizar, los requisitos de los perfiles salen mal.

## Opciones consideradas
### Opción A: Limpieza + sinónimos de la taxonomía + búsqueda por contenido + `difflib` (umbral 0,8)
- Pros: biblioteca estándar, determinista, cada coincidencia queda marcada como exacta, por contenido o difusa en el reporte de calidad.
- Contras: no entiende abreviaturas sin sinónimo (`K8s`, `ML`, `JS`): quedan como "no mapeadas".
- Costo: 40 min.
### Opción B: Embeddings de texto (por ejemplo, sentence-transformers)
- Pros: entiende sinónimos y abreviaturas.
- Contras: dependencia pesada (cientos de MB), resultados menos explicables, descarga de modelo en la demo.
- Costo: 2 h y riesgo en la demo.

## Decisión
Opción A. Las habilidades no mapeadas se reportan (no se descartan en silencio) para que la Unidad de Analítica amplíe los sinónimos. Los embeddings o un agente de IA que etiquete habilidades quedan en la hoja de ruta (fase 2).

## Consecuencias
- 29 menciones no mapeadas en los datos simulados (abreviaturas y habilidades blandas): se ven en el panel de datos.

## Cómo explicarlo al jurado
"Primero limpio el texto, luego lo busco en los sinónimos de la taxonomía y, si hay un error de digitación, uso coincidencia difusa. Lo que no reconozco no lo invento: lo reporto para que una persona amplíe la taxonomía."

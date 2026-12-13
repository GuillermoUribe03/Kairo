# ADR-0001: Stack tecnológico

- **Estado:** Aceptado provisional (modo autónomo)
- **Fecha:** 2026-12-13    **Fase:** 0
- **Aprobado por el humano:** Pendiente
- **Pregunta del reto relacionada (B4):** transversal

## Contexto
Kairo debe correr de punta a punta en el computador del humano (Windows, sin `make`, con Python 3.13, Node 22 y Docker disponibles), ser explicable ante un jurado de analítica y dejar una demo estática que funcione siempre (GitHub Pages). El tiempo disponible es de unas 8 a 10 horas de construcción.

## Opciones consideradas
### Opción A: Python (FastAPI + pandas + pydantic + SQLite) y React con Vite + TypeScript
- Pros: FastAPI genera OpenAPI solo; pandas y pydantic son el estándar en datos; SQLite viene con Python (cero instalación); React + Vite produce un sitio estático para GitHub Pages; TypeScript reduce errores entre la API y la UI.
- Contras: dos lenguajes; el frontend requiere `npm install`.
- Costo estimado en tiempo: base del plan (8 a 10 h).
### Opción B: Todo en Python con Streamlit (o Dash)
- Pros: un solo lenguaje, muy rápido para tableros.
- Contras: no se publica como sitio estático en GitHub Pages; UX menos controlable (responsive, accesibilidad, selector de rol); mezcla lógica y presentación, lo que dificulta mostrar SOLID y una API por rol.
- Costo estimado en tiempo: 20 % menos, pero sin demo estática ni API reutilizable.
### Opción C: DuckDB en lugar de SQLite
- Pros: analítica columnar rápida, lee Parquet.
- Contras: una dependencia más; con 200 estudiantes no hay diferencia de rendimiento; Power BI se conecta igual por CSV.
- Costo: similar.

## Decisión
Opción A con SQLite. Funciona en la demo (sitio estático con snapshot + API local), el humano lo puede explicar (FastAPI y React son conocidos por el jurado), responde a la necesidad de una API por rol y sigue buenas prácticas. Dependencias Python mínimas: `fastapi`, `uvicorn`, `pandas`, `pydantic`, `httpx` (cliente de las APIs simuladas), `pytest` y `ruff`. No se usa pandera: pydantic ya valida esquemas registro a registro y permite contar errores por fuente. La coincidencia difusa de habilidades usa `difflib` de la biblioteca estándar, no una librería extra.

Frontend: React 18 + Vite + TypeScript, sin framework de componentes; gráficas con SVG propio (componentes pequeños y accesibles) para no agregar una librería pesada de gráficas.

## Consecuencias
- Se gana: cero servicios externos, ejecución local en Windows con `python run.py`, documentación OpenAPI en `/docs`.
- Se sacrifica: gráficas menos sofisticadas que Plotly/ECharts (el tablero completo es Power BI).
- Deuda: si los volúmenes crecen, migrar el almacén a DuckDB o PostgreSQL sin tocar el motor (gracias al Repository).

## Cómo explicarlo al jurado
"Elegí Python porque es el lenguaje de la analítica: pandas para limpiar, pydantic para validar y FastAPI para exponer el motor con documentación automática. El frontend es React estático, así la demo funciona incluso sin servidor. Evité dependencias pesadas: todo corre con un solo comando en Windows."

# ADR-0007: Frontend con componentes propios (SVG y CSS), navegación por hash y selector de rol

- **Estado:** Aceptado provisional (modo autónomo)
- **Fecha:** 2026-12-13    **Fase:** 6
- **Aprobado por el humano:** Pendiente
- **Pregunta del reto relacionada (B4):** transversal (UX/UI)

## Contexto
El frontend debe ser responsive, accesible, en español, desplegable en GitHub Pages y rápido de construir. Las gráficas son barras, medidores y barras apiladas.

## Opciones consideradas
### Opción A: Componentes propios (barras CSS, medidor SVG) y rutas por hash
- Pros: sin dependencias extra (bundle de ~60 KB comprimido); control total del contraste, `aria-label` y foco; el enrutamiento por hash funciona en GitHub Pages sin configurar redirecciones.
- Contras: sin interacciones avanzadas (zoom, tooltips ricos).
- Costo: incluido en la fase 6.
### Opción B: Recharts o ECharts y React Router
- Pros: más tipos de gráfica y animaciones.
- Contras: +150 a 900 KB; accesibilidad de las gráficas más difícil de controlar; React Router en GitHub Pages requiere un truco de 404.
- Costo: similar, con más peso.

## Decisión
Opción A. El tablero completo y rico es responsabilidad de Power BI (B8); el frontend muestra las mismas métricas con componentes simples y accesibles.

## Consecuencias
- Un sistema visual coherente en `frontend/src/styles.css` (paleta, tipografía del sistema, componentes en `components.tsx`).
- Si en el futuro se necesitan gráficas complejas, se agrega una librería con su ADR.

## Cómo explicarlo al jurado
"Las gráficas son barras simples que hice con CSS y SVG: pesan poco, se leen bien en celular y tienen etiquetas para lectores de pantalla. El análisis profundo es para Power BI."

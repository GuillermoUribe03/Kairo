# 06. UX/UI

## Principio: una pregunta por vista, respondida en la primera pantalla

| Vista | Usuario | Pregunta principal | Qué ve sin hacer scroll |
|---|---|---|---|
| Mi ruta | Estudiante | ¿Qué tan cerca estoy de mi perfil y qué hago ahora? | Medidor de afinidad con su perfil, lo que le falta, avance del pensum y mapa de perfiles |
| Tablero del programa | Director | ¿Qué cubre el pensum frente a la industria, qué oferta abrir y a quién apoyar? | 4 indicadores y la cobertura del pensum por perfil |
| Talento por competencias | Empresas | ¿Qué estudiantes tienen las competencias que busco? | Aviso de privacidad, filtros y las mejores coincidencias |
| Catálogo y demanda | Academias | ¿Qué de mi catálogo tiene demanda y qué competencias no tienen oferta? | Competencias con brecha y poca oferta |
| Mi oferta como experto | Expertos | ¿Qué interés generan mis charlas, mentorías y retos? | Próximos eventos con interés proyectado frente a cupos |
| Panel de datos | Unidad de Analítica | ¿Qué tan confiables son los datos y de dónde viene cada uno? | Calidad por fuente |

Cada tarjeta indica a qué **pregunta del reto** responde ("Pregunta 1 del reto"), para que el jurado vea la trazabilidad en la propia interfaz.

## Flujos principales

### Estudiante (el flujo de la demo)
1. Inicio → elige un estudiante de ejemplo (cada uno muestra un caso: exploración, consolidación, cambio de interés, último semestre, sin tiempo).
2. Mi ruta → ve su etapa, su afinidad y qué le falta.
3. "Qué hago ahora" → plan de este semestre que cabe en sus horas, con "Te sugerimos esto porque…" en cada tarjeta y "Cómo se calculó" desplegable (los 4 factores del puntaje).
4. Simulador "¿y si tuviera más tiempo?" (con la API en vivo) → mueve las horas y el plan se recalcula.
5. Si cambió de interés → "Lo que ya ganaste se transfiere".
6. Semestre 8+ → perfil profesional descargable y ofertas compatibles con lo que le falta.

### Director
Indicadores → cobertura del pensum por perfil (clic para ver el detalle por competencia) → mercado frente a programa → intereses por semestre → disponibilidad → brechas → demanda de la oferta → estudiantes que necesitan apoyo → Power BI (si se configura la URL).

### Empresa
Aviso de privacidad → elige perfil o competencias → coincidencias con banda de avance, competencias, certificaciones y retos → formulario (simulado) para proponer un reto.

## Decisiones de diseño

| Decisión | Por qué |
|---|---|
| **Primero celular** (una columna; rejillas desde 720 px) | Muchos estudiantes usan el celular. Verificado a 375 px |
| Paleta: azul noche `#14213D` (institucional) y ámbar `#F2A541` (el "momento justo") | Dos colores de marca y uno por perfil, siempre el mismo en todas las vistas |
| Color por perfil: datos `#2A6F97`, software `#6A4C93`, ciberseguridad `#B23A48`, cloud `#1F8A7D` | El estudiante reconoce "su" color en el mapa, las tarjetas y el director |
| Fuente del sistema (`system-ui`) | Cero descargas, legible en cualquier dispositivo |
| Gráficas propias (barras, medidor, barras apiladas) | Lo necesario sin una librería de 300 KB a 1 MB (ADR-0007) |
| Números con su significado ("64 % · Afinidad con tu perfil objetivo") | Un porcentaje solo no dice nada |
| Explicación visible en cada sugerencia, con el cálculo desplegable | Requisito del reto: lógica explicable |
| Aviso permanente "Demo con datos simulados" | No presentar datos simulados como reales (B1.5) |
| Indicador "En vivo" o "Snapshot" en la cabecera | Saber si se está viendo la API o el respaldo |
| Selector de rol en la cabecera, sin autenticación | B8: demo sin login real |
| Rutas con `#` (hash) | Funciona en GitHub Pages sin configurar el servidor |

## Accesibilidad

- Contraste **AA**: el texto en ámbar usa `--accent-ink #7A4A00` sobre fondo claro; el gris secundario `#545D6E` sobre blanco.
- Navegación con teclado: enlace "Saltar al contenido", foco visible (contorno ámbar de 3 px), botones reales (`<button>`), pestañas con `role="tab"` y `aria-selected`.
- Formularios con `<label for>` en todos los campos; filtros de competencias con `aria-pressed`.
- Las barras tienen `role="img"` y `aria-label` con el valor; los números se muestran también en texto, no solo con color.
- `prefers-reduced-motion` desactiva las transiciones.
- `lang="es"` y títulos de pestaña por vista ("Estudiante · Kairo").
- Estilos de impresión para el perfil profesional.

## Estados

| Estado | Diseño |
|---|---|
| Cargando | Esqueleto animado y anuncio "Cargando…" para lectores de pantalla (`role="status"`, `aria-live`) |
| Error | Mensaje claro, causa y botón "Reintentar" |
| Vacío | Mensaje que explica por qué no hay datos y qué hacer (por ejemplo, "Ningún estudiante con consentimiento cumple el filtro") |
| Sin API | Cambio automático al snapshot, con el indicador "Snapshot" en la cabecera |
| Horas imputadas | La ruta muestra "6 h/semana (supuesto)" y el director ve cuántos estudiantes no reportaron horas |

## Pendiente

- Pruebas con usuarios reales (estudiantes que trabajan, directores).
- Modo oscuro.
- Pruebas automáticas de accesibilidad (axe) en CI.

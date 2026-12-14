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
| **Primero celular** (una columna; rejillas desde 700 px y 1080 px) | Muchos estudiantes usan el celular. Verificado a 375 px sin desbordes horizontales |
| **Ancho de hasta 1440 px** y márgenes que crecen con la ventana | Aprovechar pantallas grandes sin dejar huecos; las tarjetas se reparten en 2 o 3 columnas |
| Paleta complementaria: azul noche `#16263F` (chronos, el tiempo que pasa) y ámbar `#E3A23B` (kairós, el momento de actuar) | El contraste azul/ámbar separa lo institucional de la acción: lo ámbar siempre es "haz esto" |
| **Sin blanco puro**: fondo papel `#EFEAE1` y tarjetas hueso `#FAF7F1` | El blanco puro encandila en sesiones largas; el papel cálido baja el brillo sin perder contraste |
| Color por perfil, repartido en el círculo cromático con saturación pareja: datos `#2F6F9F`, software `#7A5BA6`, ciberseguridad `#C0564C`, cloud `#2A8C7E` | Ningún perfil domina y el estudiante reconoce "su" color en todas las vistas |
| Letra base de 17 px; títulos de 28 a 42 px según la ventana | Lectura cómoda en celular y en proyector durante la sustentación |
| **Una idea por tarjeta y textos cortos**; el detalle va en desplegables ("¿Por qué te la sugerimos?") | Menos texto amontonado; quien quiere el cálculo lo abre |
| Guía de 3 pasos al inicio del tablero del director | Hace la vista didáctica: dice en qué orden leerla |
| Navegación por rol con iconos en la cabecera (antes, una lista desplegable) | Las 7 vistas quedan a la vista y a un clic |
| "Tu próximo paso" destacado y el resto del plan por momento (este semestre, más adelante, intersemestral) | Responde "qué hago ahora" sin leer seis tarjetas iguales |
| Gráficas propias: medidor, radar de competencias, pesas (pensum frente a industria), columnas apiladas, barras con etiqueta arriba | Cada gráfica compara lo que hay con lo que se pide, sin una librería de 300 KB a 1 MB (ADR-0007) |
| Ilustración chronos/kairós en el inicio | Explica el nombre y las dos etapas con una imagen |
| Números con su significado ("64 % → 71 %: tu afinidad sube") | Un porcentaje solo no dice nada |
| Aviso permanente "Demo con datos simulados" | No presentar datos simulados como reales (B1.5) |
| Indicador "En vivo" o "Snapshot" en la cabecera | Saber si se está viendo la API o el respaldo |
| Rutas con `#` (hash) | Funciona en GitHub Pages sin configurar el servidor |

## Accesibilidad

- Contraste **AA**: el texto en ámbar usa `--accent-ink #7F4D05` sobre papel; el gris secundario `#586071` sobre las tarjetas hueso (más de 5:1). El texto sobre azul noche es crema `#F4EFE6`.
- Navegación con teclado: enlace "Saltar al contenido", foco visible (contorno ámbar de 3 px), botones reales (`<button>`), navegación con `aria-current="page"`, pestañas con `role="tab"` y `aria-selected`.
- Formularios con `<label for>` en todos los campos; filtros de competencias con `aria-pressed`.
- Las barras, el radar, las pesas y las columnas tienen `role="img"` y `aria-label` con el valor; los números se muestran también en texto, no solo con color.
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

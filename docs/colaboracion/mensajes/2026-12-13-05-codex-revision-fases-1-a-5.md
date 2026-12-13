# [REVISIÓN] Fases 1 a 5: entrega de la construcción
**Autor:** Codex    **Fase:** 1 a 5    **Fecha:** 2026-12-13
**Revisión de Codex N.º:** 1 de 1 permitida para este bloque (modo autónomo)

## Resumen
Revisión lanzada por Claude Code en modo autónomo con `codex-companion.mjs review --base dc3f94e --scope branch` (todo lo construido después de la fase 0). Codex dejó 4 observaciones DEBE y 2 DEBERÍA. Abajo va su texto original, sin editar.

## Texto original de Codex
# Codex Review

Target: branch diff against dc3f94e

[REVISIÓN] Codex · Fases 1–6 · 2026-12-13. La separación entre motor, repositorios y servicios es acertada, pero deben corregirse los problemas de privacidad, coincidencia laboral y disponibilidad del snapshot. Revisión estática del diff; no se ejecutaron pruebas. Preguntas de jurado: ¿Qué autoriza exactamente el consentimiento? ¿Cómo se valida que la frecuencia laboral representa el nivel exigido? ¿Cómo garantiza Kairo que una actividad recomendada realmente pueda cursarse?

Full review comments:

- [P1] Limita los datos que expone el servicio de empresas — C:/Users/guill/RetoLuisAmigo/Kairo/backend/kairo/services/servicios.py:194-199
  **DEBE · ALTA.** Aunque `talento()` filtra correctamente por consentimiento, también entrega semestre, interés declarado y modalidad preferida. Esta última incluso se publica en el snapshot sin utilizarse en la interfaz. El contrato de privacidad limita la información compartida a competencias y logros ([CLAUDE.md:382](CLAUDE.md#L382)). Define una proyección específica para empresas, elimina los atributos no autorizados y comprueba las claves permitidas tanto en la API como en el snapshot. Costo estimado: 20 minutos.

- [P1] Conserva los niveles parciales al calcular coincidencias laborales — C:/Users/guill/RetoLuisAmigo/Kairo/backend/kairo/services/servicios.py:195-195
  **DEBE · ALTA.** El filtro `n >= 1.0` elimina competencias que sí cuentan en el motor. Por ejemplo, EST-0001 tiene nivel 0,75 en GP según `fact_nivel_competencia.csv`, pero `Empresas.tsx:25` interpreta su ausencia como cero: al buscar únicamente GP obtiene 0 % en lugar de 37,5 %. Esto altera la clasificación de candidatos y contradice la comparación mediante vectores de competencias ([CLAUDE.md:426](CLAUDE.md#L426)). Conserva los niveles positivos para el cálculo y aplica el umbral únicamente a la presentación. Costo estimado: 15 minutos.

- [P2] Incluye el snapshot en el frontend servido por Docker — C:/Users/guill/RetoLuisAmigo/Kairo/Dockerfile:17-18
  **DEBE · MEDIA.** La primera etapa compila el frontend sin snapshot porque `.dockerignore` lo excluye. La segunda lo genera en `frontend/public/snapshot`, pero únicamente copia el `dist` de la primera etapa. Si falla una petición de la API, `api.ts` solicita un JSON que FastAPI no encuentra en `dist` y recibe `index.html`, por lo que falla también la alternativa exigida en [CLAUDE.md:442](CLAUDE.md#L442). Copia el snapshot generado a `frontend/dist/snapshot` y verifica la respuesta JSON dentro del contenedor. Costo estimado: 15 minutos.

- [P2] Evita aplazar eventos de fecha fija como si fueran flexibles — C:/Users/guill/RetoLuisAmigo/Kairo/backend/kairo/engine/recomendador.py:153-159
  **DEBE · MEDIA.** `_planificar()` cambia el periodo sin comprobar la fecha del evento. Los datos exportados ya muestran a EST-0026 con EV-19 asignado a `siguiente_semestre`, aunque el reto tiene una única fecha, 2027-01-03. También se traslada automáticamente al intersemestral cualquier evento que exceda la disponibilidad. El plan puede recomendar una edición inexistente. Distingue actividades flexibles de eventos fechados y, cuando estos no quepan, márcalos como incompatibles o sustitúyelos por alternativas viables. Costo estimado: 30 minutos.

- [P2] Calcula los requisitos antes de redondear las frecuencias — C:/Users/guill/RetoLuisAmigo/Kairo/backend/kairo/engine/calculos.py:109-110
  **DEBERÍA · MEDIA.** `derivar_requisitos()` redondea la frecuencia antes de aplicar el umbral y convertirla en nivel. Si 7 de 12 ofertas solicitan una competencia, el valor exacto produce 1,75 y se redondea a nivel 2; el cálculo actual usa 0,583, produce 1,749 y devuelve 1,5. Esto altera las brechas y afinidades al cambiar el volumen de ofertas, pese a que el requisito debe derivarse de su frecuencia ([CLAUDE.md:412](CLAUDE.md#L412)). Usa la proporción sin redondear para el cálculo y redondea únicamente para mostrarla. Costo estimado: 10 minutos.

- [P2] Activa explícitamente el modo snapshot en GitHub Pages — C:/Users/guill/RetoLuisAmigo/Kairo/frontend/src/api.ts:7-9
  **DEBERÍA · MEDIA.** `vite build --mode pages` selecciona el modo de Vite, pero no establece `VITE_DATA_MODE`. No hay un `.env.pages` versionado y el workflow tampoco define esa variable, por lo que `api.ts` comienza en modo `auto` y consulta `/api` en el dominio de GitHub Pages antes de cargar los archivos estáticos. Esto introduce solicitudes fallidas y hasta cuatro segundos de espera en la demo sin backend. Define la variable durante el build de Pages o utiliza `import.meta.env.MODE` para seleccionar directamente el snapshot, conforme a [CLAUDE.md:442](CLAUDE.md#L442). Costo estimado: 5 minutos.

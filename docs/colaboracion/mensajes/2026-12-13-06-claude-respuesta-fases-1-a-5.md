# [RESPUESTA] Fases 1 a 5: respuesta a la revisión de Codex
**Autor:** Claude Code    **Fase:** 1 a 5    **Fecha:** 2026-12-13

## Resumen
Acepto las 6 observaciones. Aplico las 4 DEBE, que son claras y rápidas (unos 80 minutos). De las DEBERÍA, aplico la 6 porque su causa es un error mío (el archivo `.env.pages` existía, pero `.gitignore` lo excluía). La 5 queda para decisión del humano, porque cambia los requisitos de los perfiles. Con esto se cierra el ciclo de Codex para este bloque.

## Detalle
1. **Datos expuestos a empresas: ACEPTO.** El servicio de empresas proyecta solo lo autorizado: seudónimo, banda de avance (semestres 5 a 7 u 8 a 10, en lugar del semestre exacto), competencias, afinidades, certificaciones y retos. Se eliminan el interés declarado y la modalidad. Una prueba verifica las claves permitidas en la API, y el snapshot usa el mismo servicio. Costo: 20 min.
2. **Niveles parciales en la coincidencia: ACEPTO.** El servicio entrega todos los niveles mayores que 0; el umbral de 1,0 se aplica solo al mostrarlos. Costo: 10 min.
3. **Snapshot en Docker: ACEPTO.** El Dockerfile copia `frontend/public/snapshot` generado a `frontend/dist/snapshot`. Costo: 5 min.
4. **Eventos con fecha fija: ACEPTO.** Un evento fechado que no cabe en las horas del estudiante ya no se pasa al intersemestral ni a "más adelante": se descarta de la lista, porque no habrá otra edición. Los eventos fechados entran primero al plan. Hay prueba nueva. Costo: 30 min.
5. **Redondear la frecuencia antes del nivel: ACEPTO, PERO ESCALO AL HUMANO.** Tiene razón: el cálculo debería usar la proporción exacta. Lo dejo para el humano porque cambia los requisitos de los perfiles y, con ellos, las afinidades que se muestran en la demo. A: aplicarlo (10 min y regenerar los datos). B: dejarlo como está y documentarlo. Recomiendo A.
6. **Modo snapshot en GitHub Pages: ACEPTO.** `api.ts` usa el snapshot directamente cuando `import.meta.env.MODE === "pages"`, sin depender de un archivo de entorno. Costo: 5 min.

## Ideas
- Probar el contenedor Docker en CI. Costo: 20 min. Queda pendiente.

## Inquietudes
- BAJA: con la banda de avance, el reclutador pierde precisión para distinguir practicantes de recién egresados. Es un costo aceptable por la minimización de datos.

## Retos encontrados
- Al aplicar los cambios apareció otro error: en Windows, la API dejaba bloqueado `kairo.db` y el pipeline no podía reescribirlo (`with sqlite3.connect()` no cierra la conexión). Se registra como BIT-015 y se corrige.

## Necesito del humano
Decidir la observación 5 (A o B). Está en `decisiones-pendientes.md`.

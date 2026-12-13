# Decisiones pendientes del humano

En modo autónomo, las decisiones se tomaron de forma provisional y están listadas en `REPORTE-PARA-EL-HUMANO.md` (secciones 3 y 4). Aquí quedan las que necesitan confirmación explícita.

| ID | Decisión | Supuesto provisional | ADR |
|---|---|---|---|
| DP-01 | Stack: FastAPI + pandas + SQLite + React/Vite | Aceptado provisional | ADR-0001 |
| DP-02 | Comando único `python run.py`, Docker opcional | Aceptado provisional | ADR-0002 |
| DP-03 | Snapshot JSON de respaldo para la demo estática | Aceptado provisional | ADR-0003 |
| DP-04 | Motor, pipeline, normalización y frontend | Aceptado provisional | ADR-0004 a ADR-0007 |

## DP-05: ¿Redondear la frecuencia antes de derivar el nivel requerido?
Observación 5 de Codex (revisión de las fases 1 a 5). `derivar_requisitos()` redondea la frecuencia a 3 decimales antes de multiplicar por 3. En casos límite (7 de 12 ofertas) da 1,5 en lugar de 2.

| Opción | Costo | Efecto |
|---|---|---|
| **A. Usar la proporción exacta** (recomendada por Codex y por Claude Code) | 10 min + regenerar datos | Más correcto. Pueden cambiar algunos requisitos y las afinidades de la demo |
| B. Dejarlo y documentarlo | 0 min | La demo no cambia. Con los datos actuales ningún requisito está en el límite exacto |

**Recomendación:** A, después de revisar la demo, para no cambiar los números mientras el humano no ha visto la versión actual.

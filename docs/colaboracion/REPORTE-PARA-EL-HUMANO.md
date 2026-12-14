# Reporte para el humano (modo autónomo)

_Última actualización: 2026-12-13, cierre del modo autónomo (fases 0 a 9)._

## 1. Estado en una mirada

**Kairo funciona de punta a punta** con un solo comando, tiene las 6 vistas, 117 pruebas en verde, ruff sin errores y la documentación completa de B9. Avance estimado: **93 %**. Lo que falta depende de ti: armar el `.pbix` de Power BI, hacer push y publicar en GitHub Pages, y preparar la sustentación con tus palabras.

| Fase | Avance | Nota |
|---|---|---|
| 0. Entendimiento, stack, estructura | 100 % | ADR-0001 a 0003; revisión de Codex con 3 DEBE aplicados |
| 1. Repositorio, README, CI, comando único | 100 % | `python run.py`; Docker opcional; CI y Pages en `.github/workflows/` (sin ejecutar: no hubo push) |
| 2. Generador y APIs simuladas | 100 % | 6 fuentes, semilla 42, problemas de calidad sembrados |
| 3. Pipeline, modelo dimensional, calidad | 100 % | Estrella en SQLite, calidad por regla, linaje |
| 4. Motor de recomendación | 100 % | Determinista, explicado, estrategias por etapa |
| 5. API por rol | 100 % | OpenAPI en `/docs` |
| 6. Frontend (6 vistas) | 95 % | Probado en escritorio y a 375 px. Falta: pruebas con usuarios |
| 7. Power BI | 95 % | Proyecto `analytics/powerbi/kairo-director/Kairo-Director.pbip` con modelo, relaciones, 19 medidas y 5 páginas, probado en Power BI Desktop. Falta publicarlo si se quiere embeber |
| 8. Documentación y guion | 100 % | docs 01 a 09, 7 ADR, bitácora con 17 entradas, guion de 15 min con 18 preguntas |
| 9. Revisión final | 90 % | Probado desde un clon limpio. **Falta el despliegue a GitHub Pages (requiere push: tú)** |

## 2. Cómo verlo funcionando

```powershell
python run.py
```

Abre http://localhost:8000. La primera vez tarda unos 2 minutos (crea `.venv`, instala dependencias, genera datos, corre el pipeline y compila el frontend); después, unos 10 segundos.

**Resultados de la verificación final (clon limpio del repositorio, 2026-12-13):**

| Verificación | Resultado |
|---|---|
| `python run.py --pruebas` en un clon nuevo | 116 pruebas OK + ruff OK en ~1 min, incluida la creación del entorno (después se agregó 1 prueba: 117 en total) |
| `python run.py` en el clon | Datos → pipeline → build → servidor. `/`, `/api/estudiantes/EST-0010/ruta`, `/docs`, `/mock/...` y `/snapshot/director.json` responden 200 |
| Reproducibilidad | Después de correr todo, `git status` del clon queda limpio: los datos y CSV generados son idénticos a los versionados |
| Demo estática (modo GitHub Pages) | Compilada con `--mode pages` y servida sin backend: funciona con el snapshot, sin pedir `/api` |
| Navegador | Las 6 vistas revisadas; Estudiante a 375 px (celular) |

**Recorrido sugerido:** EST-0003 (exploración) → EST-0010 (consolidación; abrir "Cómo se calculó" y mover el simulador de horas) → EST-0049 (cambio de interés) → EST-0032 (0 h libres) → Director → Empresas → Admin. El guion de sustentación se guarda fuera del repositorio, en `privado/presentacion/`.

## 3. Decisiones que tomé por ti

Todas en estado "Aceptado provisional (modo autónomo)". Lista en [decisiones-pendientes.md](decisiones-pendientes.md).

| Decisión | ADR | Si decides distinto |
|---|---|---|
| Stack Python (FastAPI, pandas, pydantic, SQLite) + React/Vite/TS | [0001](../adr/0001-stack-tecnologico.md) | Streamlit: ~3 h y se pierde la demo en Pages |
| `python run.py` como comando único; Docker opcional | [0002](../adr/0002-estructura-del-repositorio.md) | Solo Docker: la demo depende de Docker Desktop |
| Snapshot JSON de respaldo, generado con los mismos servicios | [0003](../adr/0003-demo-estatica-con-snapshot.md) | Motor en TS: 2 h y riesgo de divergencia |
| Pipeline encadenado, pydantic, estrella en SQLite | [0004](../adr/0004-pipeline-y-modelo-dimensional.md) | DuckDB: 1 h, sin cambio visible |
| Motor: requisitos desde el mercado, Strategy por etapa, coincidencia con la fórmula de afinidad (no coseno) | [0005](../adr/0005-motor-de-recomendacion.md) | Coseno: 15 min, pero premia competencias que la oferta no pide |
| Normalización de habilidades con reglas y `difflib` (sin embeddings) | [0006](../adr/0006-normalizacion-de-habilidades.md) | Embeddings: dependencia pesada (~1 GB) |
| Frontend con gráficas propias, rutas con hash | [0007](../adr/0007-frontend-sin-librerias-de-graficas.md) | ECharts: +300 KB |
| Pesos del motor (etapa, modalidad, carga, diversidad) | `backend/kairo/domain/reglas.py` | Se cambian en ese archivo sin tocar la lógica |
| Exploración: solo actividades ≤ 40 h y 2 cupos para expertos | BIT-009, BIT-010 | Quitar la regla: vuelven las certificaciones largas en semestre 3 |
| Empresas ven una banda de avance, no el semestre exacto | BIT-016 | Mostrar el semestre: 5 min, menos minimización de datos |
| Requisitos con la frecuencia exacta (DP-05) | Observación 5 de Codex | Verifiqué que con los datos actuales no cambia ningún número |

## 4. Preguntas para ti (con el supuesto que usé)

1. **¿Tienes el pensum real de Ingeniería de Sistemas?** Supuesto: pensum ilustrativo de 44 asignaturas, marcado como simulado. Si lo tienes: se reemplaza `PENSUM` en `scripts/generate_data.py` (~1 h, con los aportes a competencias).
2. **¿Vas a armar el tablero en Power BI Desktop?** Supuesto: sí, con la guía de `analytics/powerbi/README.md` (~30 min). Si no: el tablero del director en el frontend tiene las mismas métricas y está documentado como alternativa.
3. **¿El repositorio en GitHub se llamará `kairo`?** Resuelto: se llama `Kairo` (con mayúscula). La demo en Pages usa la ruta base `/Kairo/` en `frontend/vite.config.ts`, porque GitHub Pages distingue mayúsculas en la ruta.
4. **¿Quieres publicar la demo en GitHub Pages?** No hice push (instrucción del modo autónomo). Al hacer push a `main`, el workflow `pages.yml` la publica; antes hay que activar Pages con la fuente "GitHub Actions" en la configuración del repositorio.
5. **¿Te sirve la tasa de consentimiento simulada (61 de 93 estudiantes de semestre 5+)?** Supuesto: ~65 % para que la vista de empresas tenga datos y muestre el filtro.

## 5. Retos y problemas

17 entradas en la [bitácora](../08-bitacora.md). Las más útiles para la sustentación:

- **BIT-009 y BIT-010:** la fórmula optimizaba el número, no la intención de la etapa (certificaciones largas en exploración, charlas invisibles).
- **BIT-006 y BIT-007:** texto libre ("BI" en "bien") y habilidades mal escritas ("Pyhton", "PowerBI").
- **BIT-004 y BIT-016:** lo que encontró Codex (eventos futuros acreditados, datos de más para empresas, eventos con fecha aplazados).
- **BIT-015 y BIT-017:** problemas de Windows (archivo SQLite bloqueado) y de caché del navegador.
- Limitaciones declaradas: BIT-008 (abreviaturas sin mapear) y BIT-012 (no se simulan asignaturas repetidas).

## 6. Revisiones de Codex

| Bloque | Resultado | Respuesta |
|---|---|---|
| Fase 0 (plan) | 3 DEBE: aportes no expuestos, eventos futuros acreditados, periodos incoherentes | Las 3 aplicadas ([02](mensajes/2026-12-13-02-codex-revision-fase-0.md), [03](mensajes/2026-12-13-03-claude-respuesta-fase-0.md)) |
| Fases 1 a 5 (construcción) | 4 DEBE + 2 DEBERÍA: privacidad de empresas, niveles parciales, snapshot en Docker, eventos con fecha, redondeo de frecuencia, modo Pages | Las 6 aplicadas, con pruebas ([05](mensajes/2026-12-13-05-codex-revision-fases-1-a-5.md), [06](mensajes/2026-12-13-06-claude-respuesta-fases-1-a-5.md)) |
| Fases 7 a 9 (cierre) | 0 DEBE, 1 DEBERÍA: la prueba de aislamiento de `dist` no creaba el archivo externo | Aplicada y verificada: la prueba ahora falla si se quita la protección ([07](mensajes/2026-12-13-07-codex-revision-fases-7-a-9.md), [08](mensajes/2026-12-13-08-claude-respuesta-fases-7-a-9.md)) |

Las revisiones las lancé yo con el script del plugin (excepción del modo autónomo); nunca usé `/codex:rescue` ni delegué trabajo.

## 7. Lo que falta para el 100 %

| Pendiente | Quién | Tiempo |
|---|---|---|
| Publicar el tablero ya armado y, si quieres, embeberlo (`VITE_POWERBI_URL`) | Tú | 15 min |
| Push a GitHub, activar Pages y revisar que CI pase | Tú | 15 min |
| Capturas de pantalla para el README | Tú o yo | 15 min |
| Ensayar el guion con tus palabras, sobre todo la pregunta 16 (qué hizo la IA) | Tú | 1 h |
| Simulacro de jurado (`/jurado final`) | Tú lo ejecutas | 10 min |
| Opcional: probar Docker en CI, notebook de evaluación de recomendaciones | Yo | 20 a 45 min |

## 8. Qué revisar primero

1. **Corre `python run.py`** y haz el recorrido de la sección 2 (10 min).
2. **`docs/07-logica-y-criterios.md`**: las fórmulas con el ejemplo de EST-0010 paso a paso. Es lo que más preguntará el jurado.
3. **`privado/presentacion/guion-sustentacion.md`** (fuera del repositorio): el guion y las 18 preguntas.
4. **`docs/colaboracion/decisiones-pendientes.md`**: confirma o cambia las decisiones provisionales.
5. `backend/kairo/domain/reglas.py`: todos los pesos en un archivo; si alguno no te convence, cámbialo ahí.

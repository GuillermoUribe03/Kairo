# Guion de sustentación (15 minutos)

**Antes de empezar:** `python run.py` abierto en http://localhost:8000, con una pestaña en `/docs` y otra en el panel de admin. Plan B si algo falla: la demo funciona con el snapshot (el indicador de la cabecera pasa a "Snapshot").

| Min | Bloque | Qué mostrar | Qué decir (idea central) |
|---|---|---|---|
| 0:00 | **1. El problema** (1,5 min) | `docs/01-problema.md` o la pantalla de inicio | El pensum cambia despacio y la industria rápido. La oferta complementaria puede cerrar esa brecha, pero hoy está dispersa y no le habla al estudiante en su idioma. |
| 1:30 | **2. El nombre y la idea** (1,5 min) | Inicio | *Chronos* es el tiempo que pasa; *kairós*, el momento oportuno. Kairo dice a cada estudiante qué hacer **ahora**, según su etapa y su tiempo real. La idea central: **un lenguaje común de 12 competencias** para el pensum, las actividades y las ofertas laborales. |
| 3:00 | **3. Demo del estudiante** (4 min) | EST-0003 → EST-0010 → EST-0049 → EST-0032 | Ver el detalle abajo. |
| 7:00 | **4. Director, empresas y academias** (2 min) | Tablero del programa; talento por competencias | El pensum cubre el 90 % de lo que pide software, pero solo el 68 % de datos: falta BI y machine learning. Las empresas solo ven a quien autorizó, y nunca notas. |
| 9:00 | **5. Datos** (2 min) | Panel de admin: calidad, reglas, linaje | 6 fuentes simuladas con problemas sembrados a propósito. El pipeline corrigió 1.736 valores, descartó 127 registros y **reporta** 29 habilidades que no entiende en lugar de adivinarlas. |
| 11:00 | **6. Arquitectura y lógica** (2 min) | Diagrama de `docs/03-arquitectura.md`; fórmula de `docs/07` | Adapter por fuente, pipeline encadenado, modelo en estrella, Strategy por etapa, servicios por rol. La fórmula: afinidad = Σ mín(nivel, requerido) ÷ Σ requerido. 116 pruebas. |
| 13:00 | **7. Retos y decisiones** (1 min) | `docs/08-bitacora.md`, `docs/adr/` | 3 retos reales (abajo). 7 ADR con alternativas descartadas. |
| 14:00 | **8. Hoja de ruta y cierre** (1 min) | `docs/09-hoja-de-ruta.md` | Piloto con datos reales, agentes de IA que alimentan el motor (no lo reemplazan) y seguimiento a egresados para calibrar los pesos. |

## Detalle de la demo del estudiante (4 min)

1. **EST-0003, semestre 4, exploración.** "Estás explorando": no se le pide elegir. Mapa de los 4 perfiles. El plan reserva **2 encuentros con expertos** y cursos cortos que caben en sus 10 h. Abrir **"Cómo se calculó"** en una tarjeta: los 4 factores.
2. **EST-0010, semestre 6, datos.** 64 % de afinidad; le falta BI (+2,5) y machine learning (+2). Primera sugerencia: Azure AI-900, gratis, 4 h/semana, que la sube a 71 %. Mover el **simulador de horas** de 10 a 2: el plan cambia y lo que no cabe va al intersemestral.
3. **EST-0049, cambio de interés de cloud a datos.** "Lo que ya ganaste se transfiere": ya lleva 73 % del camino. Responde la **pregunta 4**.
4. **EST-0032, trabaja, hogar a cargo, 0 h libres.** El plan del semestre queda vacío a propósito: todo va al intersemestral. Responde la **pregunta 3**: Kairo no le exige lo que no puede dar, y el director lo ve en la lista de apoyo.
5. (Si hay tiempo) **EST-0023, semestre 9:** perfil profesional descargable y ofertas compatibles. **Pregunta 5**.

## Tres retos para contar (de la bitácora)

1. **La fórmula optimizaba el número, no la intención** (BIT-009 y BIT-010). En exploración, el motor recomendaba una certificación de AWS de 3 meses a un estudiante de semestre 4, y las charlas nunca aparecían porque su aporte es pequeño. Solución: reglas explícitas por etapa (solo actividades cortas y 2 cupos para expertos). Lección: no todo valor se mide en la misma escala.
2. **"BI" coincidía con "bien"** (BIT-006). El texto libre de la encuesta necesita reglas más estrictas que los campos cerrados; una prueba lo protege.
3. **La revisión externa encontró lo que no vi** (BIT-004 y BIT-016). Codex detectó que se acreditaban eventos futuros, que la vista de empresas mostraba más datos de los autorizados y que un evento con fecha fija se aplazaba a un periodo donde no existe. Todo se corrigió con pruebas.

## Cómo se trabajó (si preguntan por el uso de IA)

Claude Code construyó; Codex (GPT) revisó como abogado del diablo; yo decidí. Todo quedó registrado: `docs/colaboracion/mensajes/` (plan, revisión, respuesta, entrega), ADR para cada decisión y bitácora. Las decisiones se pueden rastrear y explicar.

---

# Preguntas probables del jurado

### Sobre la necesidad y el enfoque

**1. ¿Por qué competencias y no recomendar cursos directamente según el interés?**
Porque el interés solo no dice qué le falta al estudiante. Con un lenguaje común se puede medir lo que ya tiene (pensum + actividades), lo que exige la industria y la diferencia. Además, permite explicar cada sugerencia y transferir lo ganado si cambia de interés. Respaldo: `docs/02-solucion.md`.

**2. ¿Cómo responde Kairo a la pregunta de quien estudia, trabaja y tiene hogar?**
Con tres mecanismos: ajuste de carga (lo que no cabe baja y se va al intersemestral), ajuste de modalidad (penaliza lo presencial y el horario fijo) y un plan que nunca supera sus horas. Además, el director ve cuántos estudiantes tienen poca disponibilidad y quiénes necesitan apoyo. Ejemplo: EST-0032. Respaldo: `docs/07`, sección 6.

**3. ¿Qué pasa con un estudiante que no sabe qué quiere?**
En exploración no se le obliga: las sugerencias promedian todos los perfiles, se diversifican y reservan encuentros con expertos. En consolidación se infiere su perfil más afín y se le dice que es inferido. Pruebas: `test_exploracion_sin_interes_no_fuerza_perfil`, `test_consolidacion_sin_interes_infiere_el_perfil_mas_afin`.

### Sobre los datos

**4. ¿Los datos son reales?**
No. Todo es simulado y está marcado así en cada fuente, en la interfaz y en la documentación. El generador es reproducible (semilla 42). Los nombres de certificaciones son públicos y sus duraciones, aproximadas. El pensum es ilustrativo.

**5. ¿Cómo sabe que el nivel que exige un perfil es correcto?**
Sale de la frecuencia de cada competencia en las ofertas laborales del perfil: 3 × frecuencia, redondeado a 0,5, con un umbral de 15 %. Es una aproximación explicable, no una verdad: con datos reales se validaría con expertos de la industria y con el seguimiento a egresados. Respaldo: `docs/07`, sección 2; ADR-0005.

**5b. ¿De dónde salen las 12 competencias? ¿Las inventaron?**
Son propias, para que la demo sea explicable, pero cada una está enlazada con su equivalente en **ESCO**, la clasificación europea de competencias y ocupaciones (Comisión Europea), y cada perfil con su ocupación oficial: por ejemplo, "Analista o científico de datos" con *científico de datos* (2511.4) y *analista de datos* (2511.3). Verifiqué cada código en la API oficial de ESCO v1.2.0. La correspondencia es aproximada y el motor no usa ESCO para calcular: los requisitos salen de las ofertas. Se ve en el panel de datos, pestaña "Equivalencias ESCO". Respaldo: ADR-0008.

**6. ¿Qué hace con los datos sucios?**
Cada adaptador valida con pydantic y normaliza; cada corrección, imputación o descarte queda en `calidad_detalle` con un ejemplo, y se ve en el panel de admin. Lo que no entiende (K8s) lo reporta en lugar de adivinarlo. Respaldo: `docs/05`.

**7. ¿Cómo protege la privacidad?**
Seudónimos sin nombres; las empresas solo ven a quien dio consentimiento, y solo competencias, afinidades, certificaciones, retos y una banda de avance (nunca notas, ni horas, ni situación laboral o de hogar); Power BI se exporta sin notas. Ley 1581 de 2012. Una prueba verifica las claves permitidas. Respaldo: `docs/05`, sección de privacidad.

### Sobre la lógica

**8. ¿Por qué no usó machine learning para recomendar?**
Porque el reto pide explicar los criterios, y no hay datos históricos de resultados (qué rutas llevaron a empleo) para entrenar. Un motor de reglas es auditable: cada sugerencia dice por qué. El ML tiene lugar en la hoja de ruta, para etiquetar competencias y leer ofertas, alimentando al motor y no reemplazándolo.

**9. ¿Por qué esos pesos (1,3, 0,85, 0,75…)?**
Son supuestos razonables y están declarados en un solo archivo (`domain/reglas.py`) con su justificación. Son la principal limitación del prototipo: con datos reales se calibrarían. Lo importante es que cambiar un peso no exige tocar la lógica.

**10. ¿Por qué `mín` en la fórmula de afinidad?**
Para que sobresalir en una competencia no compense lo que falta en otra: tener programación en 3 no reemplaza no saber BI. Y para que la afinidad sea un porcentaje fácil de leer (0 a 100 %).

**11. ¿Por qué no similitud coseno para la coincidencia con ofertas?**
Porque coseno premia tener competencias que la oferta no pide y es más difícil de explicar. Se usa la misma fórmula de la afinidad con el vector de la oferta. ADR-0005.

### Sobre la arquitectura

**12. ¿No es demasiado para un prototipo (adaptadores, estrategias, repositorio)?**
Cada patrón resuelve algo concreto: 6 fuentes con formatos distintos (Adapter), dos etapas con lógica distinta (Strategy), pruebas sin base de datos (Repository). Los que no aportaban se descartaron y están documentados en `docs/04-patrones.md`.

**13. ¿Escala?**
Para una universidad, sí: el pipeline procesa 5.000 registros en 1 segundo y el motor es lineal en estudiantes × actividades. Con más volumen: DuckDB o PostgreSQL, y precálculo de rutas (ya existe en `fact_recomendacion`).

**14. ¿Qué pasa si se cae el backend en la demo?**
El frontend usa un snapshot JSON generado por los mismos servicios de la API, así que muestra exactamente lo mismo. ADR-0003.

**15. ¿Por qué SQLite y no una base de datos de verdad?**
Para el prototipo, un archivo sin servidor es más fácil de correr con un solo comando y basta para 200 estudiantes. El acceso está detrás de un repositorio, así que cambiarlo no toca el motor. ADR-0004.

### Sobre el proceso

**16. ¿Qué parte hizo usted y qué parte hizo la IA?**
Respuesta honesta: la IA (Claude Code) escribió el código siguiendo un plan por fases y un protocolo que yo definí; otra IA (Codex) lo revisó, y yo tomé las decisiones. Lo que defiendo es el planteamiento, los criterios y las decisiones, que están en los ADR, los mensajes de colaboración y la bitácora. *(Prepara esta respuesta con tus propias palabras.)*

**17. ¿Cuál fue el reto más difícil?**
Que la fórmula respetara la intención de cada etapa (BIT-009 y BIT-010): optimizar un número no basta.

**18. ¿Qué haría con un mes más?**
Conectar el pensum real de un programa piloto, etiquetar sus asignaturas con los docentes y medir si los estudiantes inscriben lo que Kairo sugiere.

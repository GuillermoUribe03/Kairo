# Bitácora de construcción

Registro de los problemas encontrados durante la construcción de Kairo y cómo se resolvieron.

| ID | Fecha | Fase | Problema | Estado |
|---|---|---|---|---|
| BIT-001 | 2026-12-13 | 0 | Inicio del modo autónomo: excepciones temporales a CLAUDE.md | Aceptado como limitación |
| BIT-002 | 2026-12-13 | 0 | El equipo del humano no tiene `make` | Resuelto |
| BIT-003 | 2026-12-13 | 0 | La primera revisión de Codex no se ejecutó (carpeta temporal inexistente) | Resuelto |
| BIT-004 | 2026-12-13 | 2 | Codex detectó 3 errores en el generador (aportes, eventos futuros, periodos) | Resuelto |
| BIT-005 | 2026-12-13 | 3 | La consola de Windows no imprime tildes ni flechas (cp1252) | Resuelto |
| BIT-006 | 2026-12-13 | 3 | "BI" como palabra clave de interés coincidía con "bien" | Resuelto |
| BIT-007 | 2026-12-13 | 3 | Errores de digitación ("Pyhton") y formas compactas ("PowerBI") no se mapeaban | Resuelto |
| BIT-008 | 2026-12-13 | 3 | Abreviaturas del mercado (K8s, ML, JS) quedan sin mapear | Aceptado como limitación |
| BIT-009 | 2026-12-13 | 4 | En exploración se recomendaba una certificación larga de AWS | Resuelto |
| BIT-010 | 2026-12-13 | 4 | Las charlas con expertos nunca aparecían en exploración | Resuelto |
| BIT-011 | 2026-12-13 | 4 | El plan llenaba las horas con cursos y dejaba fuera las mentorías de 2 h | Resuelto |
| BIT-012 | 2026-12-13 | 2 | El generador no simula que un estudiante repita una asignatura reprobada | Aceptado como limitación |
| BIT-013 | 2026-12-13 | 4 | Una prueba esperaba coincidencia "por contenido" y salía "difusa" | Resuelto |
| BIT-014 | 2026-12-13 | 1 | `run.py` creaba otro entorno virtual dentro de CI y Docker | Resuelto |
| BIT-015 | 2026-12-13 | 5 | La API dejaba bloqueado `kairo.db` en Windows | Resuelto |
| BIT-016 | 2026-12-13 | 5 | Revisión de Codex: privacidad de empresas, eventos fechados y Docker | Resuelto |
| BIT-017 | 2026-12-13 | 9 | El navegador mostraba una versión vieja del frontend | Resuelto |

## BIT-001: Inicio del modo autónomo
- **Fecha:** 2026-12-13    **Fase:** 0    **Estado:** Aceptado como limitación
- **Tipo:** colaboración entre agentes
- **Problema:** el humano estará fuera varias horas y pidió construir Kairo de principio a fin sin esperarlo. El protocolo de CLAUDE.md (Parte A) exige detenerse tras cada PLAN, RESPUESTA y ENTREGA, y que solo el humano active a Codex.
- **Causa:** instrucción explícita del humano para esta sesión (`privado/PROMPT-INICIO-AUTONOMO.md`).
- **Decisión:** se aplican estas excepciones temporales, solo durante la sesión autónoma:
  1. No se espera aprobación entre fases (A3, A6.8, A8, B1.1, B11).
  2. Las decisiones que requieren aprobación se toman con los criterios de A9 y se registran como ADR con estado "Aceptado provisional (modo autónomo)".
  3. Las preguntas para el humano no se hacen en el chat: van al reporte con el supuesto usado.
  4. Codex: como máximo una revisión al cierre de cada fase, lanzada por Claude Code con el comando de revisión del plugin; se registra con el protocolo, se responde una vez y se aplican solo las observaciones DEBE claras y rápidas. Prohibido `/codex:rescue` y delegar trabajo. Si Codex falla, se sigue sin él.
  5. Sin `git push` ni publicaciones; solo commits locales.
  6. No se borran archivos que Claude Code no haya creado.
- **Resultado:** el estado y las decisiones se resumen en `docs/colaboracion/REPORTE-PARA-EL-HUMANO.md`.
- **Relacionado:** `docs/colaboracion/TABLERO.md`.
- **Lección:** cuando el humano no está, las decisiones no se congelan: se toman con criterios explícitos y quedan marcadas como provisionales para revisarlas.

## BIT-002: El equipo del humano no tiene `make`
- **Fecha:** 2026-12-13    **Fase:** 0    **Estado:** Resuelto
- **Tipo:** entorno
- **Problema:** al verificar el entorno (Python 3.13.7, Node 22.15.1, npm 11.4, Docker 28.5, Git 2.51) se encontró que `make` no está instalado en Windows.
- **Causa:** `make` no viene con Windows.
- **Decisión:** el comando único es `python run.py` (ADR-0002). Docker queda como alternativa.
- **Resultado:** el orquestador funciona sin herramientas adicionales.
- **Relacionado:** ADR-0002.
- **Lección:** verificar el entorno real antes de elegir herramientas evita que la demo dependa de algo que no está instalado.

## BIT-003: La primera revisión de Codex no se ejecutó
- **Fecha:** 2026-12-13    **Fase:** 0    **Estado:** Resuelto
- **Tipo:** colaboración entre agentes
- **Problema:** la orden de revisión terminó con código 0, pero no había salida de Codex.
- **Causa:** la salida se redirigía a una carpeta temporal que todavía no existía, así que el comando nunca llegó a ejecutarse.
- **Decisión:** crear la carpeta y relanzar. Como la primera vez Codex no revisó nada, la segunda ejecución sigue siendo la única revisión de la fase.
- **Resultado:** revisión registrada en `docs/colaboracion/mensajes/2026-12-13-02-codex-revision-fase-0.md`.
- **Lección:** verificar la salida, no solo el código de salida.

## BIT-004: Codex detectó 3 errores en el generador
- **Fecha:** 2026-12-13    **Fase:** 2    **Estado:** Resuelto
- **Tipo:** datos
- **Problema:** (1) los aportes de las asignaturas no salían en ninguna fuente; (2) se acreditaban eventos posteriores a la fecha de la demo; (3) los periodos académicos mezclaban la paridad del semestre con el calendario.
- **Causa:** el primer borrador del generador se escribió pensando en el motor y no en el contrato de cada fuente.
- **Decisión:** exponer `aportes_competencias` en `api-academica /asignaturas`; fecha de corte fija (2026-12-13) para acreditar y recomendar eventos; periodos calculados desde un índice común.
- **Resultado:** pruebas `test_ninguna_actividad_completada_es_futura` y `test_periodos_coherentes`.
- **Relacionado:** mensajes 02 y 03 de `docs/colaboracion/mensajes/`.
- **Lección:** un revisor externo encuentra fallas de coherencia temporal que el constructor no ve.

## BIT-005: La consola de Windows no imprime tildes ni flechas
- **Fecha:** 2026-12-13    **Fase:** 3    **Estado:** Resuelto
- **Tipo:** entorno
- **Problema:** `UnicodeEncodeError: 'charmap'` al imprimir el reporte de calidad.
- **Causa:** la consola de Windows usa cp1252 por defecto.
- **Decisión:** `run.py` reconfigura la salida a UTF-8 y define `PYTHONIOENCODING=utf-8`.
- **Resultado:** el reporte se imprime bien en Windows.
- **Lección:** probar en el sistema operativo de la demo, no solo en el de desarrollo.

## BIT-006: "BI" como palabra clave de interés coincidía con "bien"
- **Fecha:** 2026-12-13    **Fase:** 3    **Estado:** Resuelto
- **Tipo:** datos
- **Problema:** la normalización del interés en texto libre buscaba subcadenas, así que "bien" o "híbrida" podían leerse como BI (perfil de datos).
- **Causa:** búsqueda con `in` en lugar de límites de palabra.
- **Decisión:** expresiones regulares con límite de palabra (`\bbi\b`).
- **Resultado:** prueba `test_interes_no_confunde_subcadenas`.
- **Lección:** el texto libre necesita reglas más estrictas que los campos cerrados.

## BIT-007: Errores de digitación y formas compactas no se mapeaban
- **Fecha:** 2026-12-13    **Fase:** 3    **Estado:** Resuelto
- **Tipo:** datos
- **Problema:** "Pyhton" no llegaba al umbral difuso de 0,85 y "PowerBI" no coincidía con el sinónimo "power bi".
- **Causa:** umbral demasiado estricto para palabras cortas; la comparación compacta no quitaba espacios al sinónimo.
- **Decisión:** umbral 0,8 y comparación sin espacios en ambos lados.
- **Resultado:** 13 casos en `test_normalizador_de_habilidades`.
- **Lección:** cada regla de limpieza necesita casos de prueba con los datos sucios reales.

## BIT-008: Abreviaturas del mercado quedan sin mapear
- **Fecha:** 2026-12-13    **Fase:** 3    **Estado:** Aceptado como limitación
- **Tipo:** datos
- **Problema:** 29 menciones (K8s, ML, JS, "English B2", habilidades blandas) no se reconocen.
- **Causa:** la coincidencia difusa no puede adivinar abreviaturas.
- **Decisión:** no inventar el mapeo: se reportan como "no mapeadas" en el panel de datos para que una persona amplíe los sinónimos (ADR-0006). Un agente de IA etiquetador queda en la hoja de ruta.
- **Resultado:** visible en el panel de admin, pestaña "Reglas aplicadas".
- **Lección:** reportar lo que no se entiende es mejor que adivinar.

## BIT-009: En exploración se recomendaba una certificación larga de AWS
- **Fecha:** 2026-12-13    **Fase:** 4    **Estado:** Resuelto
- **Tipo:** código
- **Problema:** a un estudiante de semestre 4 sin perfil definido, la primera sugerencia era AWS Solutions Architect (3 meses).
- **Causa:** en exploración el cierre de brecha se promedia sobre todos los perfiles, y una certificación que sube 3 competencias gana aunque el peso de etapa la baje.
- **Decisión:** en exploración solo se admiten charlas, mentorías, cursos o actividades de hasta 40 horas (B3: "charlas y cursos cortos"). Alternativa descartada: dividir el puntaje por las horas, más difícil de explicar.
- **Resultado:** prueba `test_exploracion_solo_actividades_cortas_y_con_expertos`.
- **Lección:** la fórmula debe respetar la intención de la etapa, no solo optimizar un número.

## BIT-010: Las charlas con expertos nunca aparecían en exploración
- **Fecha:** 2026-12-13    **Fase:** 4    **Estado:** Resuelto
- **Tipo:** código
- **Problema:** una charla aporta 0,25 a una competencia, así que su cierre de brecha es muy pequeño y nunca entraba en el top 6.
- **Causa:** el cierre de brecha mide competencias, pero el valor de una charla en exploración es descubrir un perfil.
- **Decisión:** se reservan 2 cupos de la lista para charlas o mentorías (las mejor puntuadas, diversificadas por perfil), con una razón explícita.
- **Resultado:** cada estudiante en exploración ve al menos 2 encuentros con expertos.
- **Lección:** no todo valor se mide en la misma escala: a veces se resuelve con una regla explícita, no con un peso.

## BIT-011: El plan dejaba fuera las mentorías de 2 horas
- **Fecha:** 2026-12-13    **Fase:** 4    **Estado:** Resuelto
- **Tipo:** código
- **Problema:** el plan semanal se llenaba en orden de puntaje, así que los cursos agotaban las horas antes de llegar a las mentorías.
- **Decisión:** los encuentros con expertos entran primero al plan (son cortos y de alto valor en exploración).
- **Resultado:** el plan de EST-0003 incluye mentorías y cursos dentro de sus 10 h.
- **Lección:** el orden de asignación también es una decisión de diseño.

## BIT-012: El generador no simula asignaturas repetidas
- **Fecha:** 2026-12-13    **Fase:** 2    **Estado:** Aceptado como limitación
- **Tipo:** datos
- **Problema:** un estudiante que reprueba una asignatura no la vuelve a cursar en los datos simulados.
- **Causa:** simplificación del generador para el tiempo disponible.
- **Decisión:** se documenta; el motor solo cuenta las asignaturas aprobadas, así que el resultado es conservador.
- **Lección:** declarar las simplificaciones evita que el jurado las encuentre como errores.

## BIT-013: Una prueba esperaba coincidencia "por contenido" y salía "difusa"
- **Fecha:** 2026-12-13    **Fase:** 4    **Estado:** Resuelto
- **Tipo:** código
- **Problema:** "PowerBI" se mapeaba bien a BI, pero por el método difuso.
- **Causa:** ver BIT-007 (comparación compacta incompleta). La prueba encontró el error.
- **Resultado:** 113 pruebas en verde.
- **Lección:** probar el método, no solo el resultado, muestra si la regla correcta es la que actúa.

## BIT-014: `run.py` creaba otro entorno virtual dentro de CI y Docker
- **Fecha:** 2026-12-13    **Fase:** 1    **Estado:** Resuelto
- **Tipo:** entorno
- **Problema:** `run.py` crea `.venv` si no se está ejecutando dentro de él; en GitHub Actions y Docker las dependencias ya están instaladas.
- **Decisión:** se omite el entorno si existen las variables `CI` o `KAIRO_SIN_VENV`.
- **Lección:** el comando único debe funcionar igual en la máquina del humano, en CI y en un contenedor.

## BIT-015: La API dejaba bloqueado `kairo.db` en Windows
- **Fecha:** 2026-12-13    **Fase:** 5    **Estado:** Resuelto
- **Tipo:** entorno
- **Problema:** con el servidor encendido, `python run.py --solo-pipeline` fallaba con `PermissionError: [WinError 32]` al reescribir el almacén.
- **Causa:** `with sqlite3.connect(...)` confirma la transacción, pero **no cierra** la conexión; en Windows un archivo abierto no se puede borrar.
- **Decisión:** `with closing(sqlite3.connect(...)) as con, con:` en el pipeline, el repositorio y la exportación.
- **Resultado:** el pipeline se puede volver a correr sin apagar la API.
- **Lección:** el administrador de contexto de `sqlite3` no hace lo que su nombre sugiere; conviene leer la documentación.

## BIT-016: Revisión de Codex de las fases 1 a 5 (privacidad, eventos y Docker)
- **Fecha:** 2026-12-13    **Fase:** 5    **Estado:** Resuelto
- **Tipo:** colaboración entre agentes
- **Problema:** Codex encontró 4 DEBE: la vista de empresas exponía el semestre, el interés y la modalidad; el umbral de nivel 1 borraba niveles parciales de la coincidencia; Docker servía el frontend sin snapshot; los eventos con fecha fija se aplazaban a un periodo en el que no existen.
- **Decisión:** proyección mínima para empresas (banda de avance) con prueba de claves permitidas; niveles parciales en el cálculo; snapshot copiado en `dist`; eventos fechados primero en el plan y descartados si no caben. Una observación DEBERÍA (redondeo de la frecuencia) se escala al humano.
- **Resultado:** 115 pruebas en verde; ningún evento queda fuera de "este semestre" en `fact_recomendacion`.
- **Relacionado:** mensajes 05 y 06 de `docs/colaboracion/mensajes/`.
- **Lección:** la privacidad no es solo filtrar quién aparece, también qué campos se muestran.

## BIT-017: El navegador mostraba una versión vieja del frontend
- **Fecha:** 2026-12-13    **Fase:** 9    **Estado:** Resuelto
- **Tipo:** código
- **Problema:** después de recompilar, la vista de empresas aparecía vacía: el navegador usaba un `index.html` guardado que apuntaba al JavaScript anterior, incompatible con la nueva respuesta de la API.
- **Causa:** el servidor entregaba `index.html` sin cabeceras de caché, y el navegador lo reutilizaba.
- **Decisión:** `Cache-Control: no-cache` para `index.html` y el snapshot; los archivos de `/assets` llevan un hash en el nombre y se pueden guardar en caché.
- **Resultado:** prueba `test_frontend_sin_cache_y_sin_salir_de_dist`, que además verifica que no se sirvan archivos fuera de `dist`.
- **Lección:** en una demo se recompila muchas veces; la caché tiene que estar pensada desde el servidor.

## BIT-018: Rediseño visual tras la revisión del humano
- **Fecha:** 2026-12-13    **Fase:** 9    **Estado:** Resuelto
- **Tipo:** UX/UI
- **Problema:** al revisar la demo, el humano encontró letra muy pequeña, demasiado texto amontonado, tarjetas pequeñas o mal repartidas (la de presentación del inicio dejaba media tarjeta vacía), blanco puro que encandila, paleta sin criterio claro y gráficas pobres en los tableros.
- **Causa:** se priorizó que todo funcionara de punta a punta; el sistema visual se quedó en un mínimo (letra de 12 a 14 px, ancho de 1120 px, blanco `#FFF`, barras con etiquetas que se partían en varias líneas).
- **Decisión:** nuevo sistema visual sin dependencias nuevas: paleta complementaria azul noche y ámbar con fondos de papel (sin blanco puro), letra base de 17 px, ancho de hasta 1440 px, navegación por rol con iconos, ilustración chronos/kairós en el inicio, "Tu próximo paso" destacado, radar de competencias, gráfico de pesas para pensum frente a industria, columnas apiladas para intereses y guía de lectura en el tablero del director. Detalle en `docs/06-ux-ui.md`.
- **Resultado:** las 7 vistas revisadas en el navegador a 1440 px y a 375 px, sin desbordes horizontales; 117 pruebas y ruff en verde; los dos builds (local y Pages) compilan.
- **Lección:** que funcione no basta para una demo: si el jurado no entiende la pantalla en segundos, la lógica de fondo no se ve.

## BIT-019: La taxonomía decía "inspirada en ESCO" sin un solo código oficial
- **Fecha:** 2026-12-14    **Fase:** 9    **Estado:** Resuelto
- **Tipo:** datos
- **Problema:** al preparar la sustentación, el humano preguntó si se había usado ESCO u O*NET. La respuesta honesta era que no: la taxonomía era propia y solo tomaba la idea de ESCO, aunque CLAUDE.md la describe como "basada en ESCO u O*NET".
- **Causa:** en el modo autónomo se priorizó que el motor funcionara; el enlace con un estándar quedó como frase y no como dato.
- **Decisión:** enlazar cada competencia con 1 o 2 conceptos ESCO y cada perfil con 1 o 2 ocupaciones ESCO, buscándolos y **verificándolos uno por uno en la API oficial de ESCO v1.2.0**, con las etiquetas oficiales en español (ADR-0008). No se importó ESCO completo (queda en la hoja de ruta).
- **Resultado:** 17 conceptos y 7 ocupaciones en `dim_competencia_esco` y `dim_perfil_esco`, exportados a Power BI, visibles en el panel de datos (pestaña "Equivalencias ESCO") y en el mapa de perfiles del estudiante. Prueba `test_competencias_y_perfiles_enlazados_con_esco`; 118 pruebas en verde. Los resultados del motor no cambian.
- **Lección:** si un documento dice "basado en un estándar", tiene que haber un dato que lo demuestre.


## BIT-020: El tablero de Power BI existía solo como guía
- **Fecha:** 2026-12-14    **Fase:** 7    **Estado:** Resuelto
- **Tipo:** datos
- **Problema:** al preparar las preguntas del jurado, el humano notó que el `.pbix` no estaba construido: solo había CSV y una guía de 30 minutos.
- **Causa:** en el modo autónomo se dejó para el humano porque requería Power BI Desktop.
- **Decisión:** generar un **proyecto de Power BI** (`.pbip`, texto versionable) con `scripts/generar_powerbi.py`: 20 tablas leídas desde los CSV publicados en GitHub (o una carpeta local, con el parámetro `CarpetaDatos`), relaciones del modelo dimensional, 19 medidas DAX y 5 páginas con la paleta de Kairo. Se probó abriéndolo y actualizándolo en Power BI Desktop.
- **Retos al probarlo:** (1) la columna `nivel` de `dim_oferta_laboral` es texto ("practicante") y se convertía a número como el `nivel` de otras tablas: se tipó por tabla. (2) "% con brecha" pasaba del 100 % porque el numerador contaba también estudiantes en exploración: se filtró a consolidación. (3) Sin un perfil elegido, el gráfico de pensum sumaba los cuatro perfiles: la medida solo responde con un perfil y el segmentador empieza en "Analista o científico de datos".
- **Resultado:** las cifras coinciden con la web (200 estudiantes, 67 % con interés, 50 % de afinidad, cobertura de datos 68 %).
- **Lección:** un tablero no está terminado hasta abrirlo con los datos reales del modelo; las tres fallas solo aparecieron al actualizar.

## BIT-021: Llamábamos "estrella" a un modelo que es una constelación
- **Fecha:** 2026-12-14    **Fase:** 7    **Estado:** Resuelto
- **Tipo:** datos
- **Problema:** al preparar el correo de entrega, el humano preguntó si el tablero era de verdad un modelo en estrella. Al revisarlo: tiene 7 tablas de hechos que comparten dimensiones (constelación), dos ramas de copo de nieve para ESCO, agregados y tablas de gobierno sin relaciones; además `agg_estudiantes_apoyo` no estaba relacionada y `dim_oferta_laboral` quedaba huérfana en Power BI.
- **Causa:** se usó "estrella" como nombre genérico de "modelo dimensional".
- **Decisión:** nombrarlo con precisión (constelación) en la documentación; relacionar `agg_estudiantes_apoyo[id]` con `dim_estudiante`; quitar `dim_oferta_laboral` del tablero (sigue en el almacén SQLite y en los CSV; lo que piden las ofertas ya está en `fact_requerimiento_perfil`).
- **Resultado:** 20 tablas y 20 relaciones en el tablero, probado en Power BI Desktop; la lista de apoyo responde a los filtros.
- **Lección:** los nombres técnicos también se sustentan: usar el término exacto evita una pregunta difícil del jurado.


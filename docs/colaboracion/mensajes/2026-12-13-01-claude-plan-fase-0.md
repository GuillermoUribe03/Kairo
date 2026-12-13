# [PLAN] Fase 0: entendimiento del reto, stack y estructura
**Autor:** Claude Code    **Fase:** 0    **Fecha:** 2026-12-13

## Resumen
Propongo construir Kairo como un monorepo Python + React que corre con `python run.py`: fuentes simuladas servidas como APIs independientes, un pipeline ETL con reporte de calidad hacia un modelo dimensional en SQLite, un motor determinista de competencias y recomendaciones, una API por rol y un frontend estático con snapshot de respaldo. Modo autónomo: no hay preguntas en el chat; los supuestos van al reporte.

## Detalle
**Lo que entendí del reto (10 líneas):**
1. La Universidad Luis Amigó quiere que el estudiante vea su trayectoria completa: progreso, competencias y oportunidades complementarias.
2. El pensum cambia lento (registro calificado); la industria cambia rápido. La oferta complementaria puede cerrar esa brecha si se conecta con cada estudiante.
3. Kairo usa un modelo común de 12 competencias (0 a 3) que describe asignaturas, actividades y perfiles en el mismo lenguaje.
4. Los requisitos de cada perfil se derivan de las ofertas laborales (frecuencia de cada habilidad), no se fijan a mano.
5. Dos etapas: exploración (semestres 1 a 4, variedad) y consolidación (5 en adelante, cerrar brecha del perfil elegido).
6. Las recomendaciones respetan el tiempo real del estudiante (trabaja, hogar, horas, modalidad).
7. Si cambia de interés, se muestra cuánto de lo ganado se transfiere.
8. Director, empresas, academias, expertos y admin tienen su vista; las empresas solo ven perfiles con consentimiento.
9. Lo que se evalúa: producto funcional, tratamiento de datos, lógica explicable, decisiones (ADR) y retos (bitácora).
10. Todo con datos simulados marcados como tales y con problemas de calidad tratados.

**Stack y estructura:** ADR-0001 (stack), ADR-0002 (estructura y `python run.py`), ADR-0003 (snapshot de respaldo).

**Orden de construcción:** rebanada vertical delgada (datos → pipeline → motor → API → vista estudiante), luego profundizar fases 2 a 9 de B12.

## Ideas
- Simulador "¿y si tuviera más horas?" en Mi ruta (pregunta 3). Beneficio: muestra el ajuste de carga en vivo. Costo: 30 min (solo modo API).
- Reporte de calidad con linaje por registro (fuente, campo, regla aplicada). Beneficio: responde "fuentes y tratamiento de datos". Costo: incluido en fase 3.

## Inquietudes
- MEDIA: el alcance de B12 suma ~12 h y hay 8 a 10 h. Propuesta: Expertos y Admin con vistas de solo lectura; CI y Docker mínimos.
- BAJA: Power BI no se puede armar sin el humano. Propuesta: CSV + guía + tablero alternativo en el frontend.

## Retos encontrados
- `make` no está instalado (BIT-002). Resuelto con `python run.py`.

## Necesito del humano
Nada bloqueante. Las preguntas y supuestos están en `REPORTE-PARA-EL-HUMANO.md`, sección 4.

## Qué debe revisar Codex
1. Si el stack (ADR-0001) y el comando único (ADR-0002) son razonables para una demo en Windows.
2. Si derivar los requisitos de perfil desde la frecuencia en ofertas es defendible.
3. Si el snapshot (ADR-0003) introduce riesgos de inconsistencia.
4. Qué recortar primero si el tiempo no alcanza.

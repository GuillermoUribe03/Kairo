# Bitácora de construcción

Registro de los problemas encontrados durante la construcción de Kairo y cómo se resolvieron.

| ID | Fecha | Fase | Problema | Estado |
|---|---|---|---|---|
| BIT-001 | 2026-12-13 | 0 | Inicio del modo autónomo: excepciones temporales a CLAUDE.md | Aceptado como limitación |
| BIT-002 | 2026-12-13 | 0 | El equipo del humano no tiene `make` | Resuelto |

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

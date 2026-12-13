# 07. Lógica y criterios del motor

El motor es **determinista y explicable**: los mismos datos dan siempre el mismo resultado, y cada recomendación dice por qué se sugiere. No hay modelos de caja negra. Todos los pesos están en `backend/kairo/domain/reglas.py`.

## 1. Nivel de cada competencia

```
nivel(c) = mín(3, Σ aportes de asignaturas aprobadas + Σ aportes de actividades completadas)
```

- Cada asignatura del pensum declara su aporte a 1 a 3 competencias (por ejemplo, Bases de datos I aporta 1,0 a BD).
- Cada actividad aporta según su tipo: charla o mentoría **0,25**, curso o reto **0,5**, certificación **0,75**, diplomado **1,0**. Criterio: profundidad y evaluación (una charla sensibiliza, una certificación evalúa).
- Solo cuentan asignaturas **aprobadas** y actividades **anteriores a la fecha de corte**.
- Escala: 0 sin evidencia, 1 básico, 2 intermedio, 3 avanzado.

## 2. Lo que exige cada perfil (derivado del mercado)

```
frecuencia(p, c) = ofertas del perfil p que piden c ÷ ofertas del perfil p
requerido(p, c)  = redondeo a 0,5 de (3 × frecuencia), si frecuencia ≥ 0,15
```

El nivel requerido **no se fija a mano**: sale de las 152 ofertas laborales simuladas. Si 9 de cada 10 ofertas de datos piden estadística, el perfil de datos exige 2,5 en estadística. Una competencia que piden menos del 15 % de las ofertas no se exige. La frecuencia se usa exacta y se redondea solo para mostrarla.

**Ejemplo real, perfil "Analista o científico de datos" (38 ofertas):**

| Competencia | Frecuencia | 3 × frecuencia | Requerido |
|---|---|---|---|
| Estadística y análisis | 0,895 | 2,68 | **2,5** |
| Programación | 0,868 | 2,61 | **2,5** |
| Visualización y BI | 0,816 | 2,45 | **2,5** |
| Bases de datos | 0,763 | 2,29 | **2,5** |
| Machine learning | 0,605 | 1,82 | **2,0** |
| Comunicación | 0,474 | 1,42 | **1,5** |
| Nube | 0,184 | 0,55 | **0,5** |
| Ingeniería de software | 0,132 | — | no se exige (< 0,15) |
| Gestión de proyectos | 0,079 | — | no se exige (< 0,15) |

Σ requerido = 14,0

## 3. Afinidad y brecha

```
afinidad(perfil) = Σ mín(nivel(c), requerido(c)) ÷ Σ requerido(c)
brecha(c)        = requerido(c) − nivel(c), si es positiva
```

`mín` hace que **pasarse** en una competencia no compense lo que falta en otra: tener programación en 3 no reemplaza no saber de BI.

**Ejemplo real: EST-0010** (semestre 6, interés en datos, 10 h/semana, no trabaja).

| Competencia | Nivel | Requerido | mín | Brecha |
|---|---|---|---|---|
| Programación | 3,0 | 2,5 | 2,5 | — |
| Bases de datos | 2,5 | 2,5 | 2,5 | — |
| Estadística | 2,5 | 2,5 | 2,5 | — |
| Visualización y BI | 0,0 | 2,5 | 0,0 | **2,5** |
| Machine learning | 0,0 | 2,0 | 0,0 | **2,0** |
| Comunicación | 1,25 | 1,5 | 1,25 | 0,25 |
| Nube | 0,25 | 0,5 | 0,25 | 0,25 |
| **Total** | | **14,0** | **9,0** | |

afinidad = 9,0 ÷ 14,0 = **0,643 → 64 %**. Su mayor brecha es BI y machine learning: el pensum ilustrativo casi no las forma.

## 4. Puntaje de una actividad

```
puntaje = cierre_de_brecha × ajuste_etapa × ajuste_modalidad × ajuste_carga × 100
```

| Factor | Exploración (semestres 1 a 4) | Consolidación (semestre 5+) |
|---|---|---|
| **Cierre de brecha** | Promedio de lo que sube la afinidad con **los 4 perfiles** (favorece lo que abre puertas) | Lo que sube la afinidad con **el perfil objetivo** |
| **Ajuste de etapa** | charla 1,3 · mentoría 1,2 · curso 1,2 · reto 0,9 · certificación 0,8 · diplomado 0,6 | charla 0,7 · mentoría 0,9 · curso 1,0 · reto 1,3 · certificación 1,3 · diplomado 1,2 |
| **Ajuste de modalidad** (si trabaja) | virtual 1,0 · híbrida 0,8 · presencial 0,6; × 0,85 si tiene horario fijo | igual |
| Hogar a cargo | × 0,9 si tiene horario fijo | igual |
| **Ajuste de carga** | 1,0 si cabe; si no, disponibles ÷ requeridas (mínimo 0,3) y va al **intersemestral** | igual |

**Ejemplo real: primera sugerencia para EST-0010, *Microsoft Azure AI Fundamentals AI-900*** (certificación, virtual, 4 h/semana, 20 h, gratis, aporta 0,75 a ML y 0,75 a Nube):

1. Nuevos niveles: ML 0 → 0,75; Nube 0,25 → 1,0.
2. Nueva Σ mín: 9,0 + mín(0,75, 2,0) + (mín(1,0, 0,5) − 0,25) = 9,0 + 0,75 + 0,25 = 10,0.
3. Nueva afinidad = 10,0 ÷ 14,0 = 0,714. **Cierre = 0,714 − 0,643 = 0,0714**.
4. Ajuste de etapa (certificación en consolidación) = 1,3. Modalidad = 1,0 (no trabaja). Carga = 1,0 (4 h ≤ 10 h).
5. **Puntaje = 0,0714 × 1,3 × 1,0 × 1,0 × 100 = 9,3**.

Explicación que ve el estudiante: *"Te sugerimos esta certificación porque sube tu afinidad con Analista o científico de datos de 64 % a 71 %: fortalece Machine learning (0 → 0,75), Nube (0,25 → 1). En tu etapa (consolidación) este tipo de actividad pesa más. No tiene costo."*

La misma cuenta está en la prueba `test_puntaje_es_el_producto_de_los_factores` con un catálogo pequeño (afinidad 0,5 → 0,6875; puntaje = 0,1875 × 1,3 × 100 = 24,375).

## 5. Reglas de la lista final

| Regla | Por qué | Dónde |
|---|---|---|
| Se excluye lo ya completado y los eventos pasados | No sugerir lo imposible | `Recomendador.candidatas` |
| Se excluye lo que no cierra ninguna brecha (cierre = 0) | No hacer perder tiempo | `recomendar` |
| En exploración solo charlas, mentorías, cursos o actividades de hasta 40 h | B3: "charlas y cursos cortos"; evita sugerir una certificación de 3 meses en semestre 2 (BIT-009) | `EstrategiaExploracion.admite` |
| En exploración, **2 cupos reservados** para charlas o mentorías con expertos | Su aporte en competencias es pequeño, pero su valor es descubrir perfiles (BIT-010) | `CUPOS_EXPERTOS_EXPLORACION` |
| En exploración, **diversidad**: cada actividad extra que favorece al mismo perfil multiplica su puntaje por 0,75 | Que el estudiante conozca varios perfiles | `_diversificar` |
| Un evento con fecha fija que no cabe en sus horas **no se recomienda** | No hay otra edición: aplazarlo sería sugerir algo que no existirá (revisión de Codex) | `recomendar` y `_planificar` |
| Lista de 6 sugerencias, ordenadas por puntaje | Suficiente para elegir sin abrumar | `N_RECOMENDACIONES` |

## 6. El plan semanal (pregunta 3)

Las sugerencias se reparten en tres periodos sin superar las horas disponibles:

1. Primero entran los **eventos con fecha** (charlas y mentorías de 1 a 2 h).
2. Luego las actividades flexibles, por puntaje, mientras quepan: **"este semestre"**.
3. Las que no caben en lo que queda: **"siguiente semestre"**.
4. Las que piden más horas semanales de las que el estudiante tiene: **"intersemestral"**.

**Ejemplo real: EST-0032** (semestre 8, trabaja, hogar a cargo, **0 h/semana**): las 6 sugerencias van al intersemestral, y el plan del semestre queda vacío a propósito. El sistema no le exige lo que no puede dar, y su caso aparece en la lista de apoyo del director.

**Ejemplo real: EST-0001** (trabaja, 8 h/semana): el *Diplomado en desarrollo full stack* (virtual, con horario fijo) baja con ajuste de modalidad 0,85, y la explicación lo dice: *"Baja en la lista porque trabajas y es virtual con horario fijo."*

## 7. Casos borde

| Caso | Comportamiento | Prueba |
|---|---|---|
| Sin interés definido, en exploración | No se fuerza un perfil; se recomienda para todos | `test_exploracion_sin_interes_no_fuerza_perfil` |
| Sin interés definido, en consolidación | Se infiere el perfil con mayor afinidad y se le dice ("inferido") | `test_consolidacion_sin_interes_infiere_el_perfil_mas_afin` |
| Sin horas disponibles | Todo va al intersemestral; los eventos fechados no se sugieren | `test_estudiante_sin_horas_todo_es_intersemestral` |
| Sin encuesta | Se imputan 6 h/semana y se marca como imputado | `test_reporte_de_calidad_detecta_los_problemas_sembrados` |
| Último semestre (8+) | Perfil profesional exportable, sin notas | `test_ultimo_semestre_tiene_perfil_profesional_sin_notas` |
| Cambio de interés | Se muestra qué competencias se transfieren | `test_cambio_de_interes_transfiere_lo_ganado` |
| Nivel que supera el máximo | Se recorta a 3 | `test_nivel_tiene_tope_en_3` |

## 8. Cambio de interés (pregunta 4)

Para cada perfil se muestra la afinidad actual y qué competencias ya ganadas aportan:

**Ejemplo real: EST-0049** (semestre 7) pasó de **cloud** a **datos**. Lo que ya tiene le da 73 % de afinidad con datos (estadística, programación, bases de datos y comunicación se transfieren) frente al 72 % que tenía con cloud. El mensaje es: *"no empiezas de cero"*.

## 9. Coincidencia con ofertas y talento (pregunta 5)

```
coincidencia(estudiante, oferta) = Σ mín(nivel(c), requerido_oferta(c)) ÷ Σ requerido_oferta(c)
```

Es la misma fórmula de la afinidad, con el vector de la oferta (nivel por seniority: practicante 1,5, junior 2,0, semi-senior 2,5). Se prefirió a la similitud coseno porque **no premia tener competencias que la oferta no pide** y se explica igual que la afinidad (ADR-0005). En la vista de empresas, con competencias elegidas: `Σ mín(nivel, 2) ÷ (2 × n)`.

## 10. Lista de apoyo del director

Estudiantes en consolidación con al menos un motivo: afinidad < 60 %, ≤ 4 h/semana, trabaja y tiene hogar a cargo, o sin perfil definido. Prioridad = (1 − afinidad) + 0,1 × semestre/10 + 0,15 si tiene ≤ 4 h + 0,1 si trabaja y tiene hogar.

## Limitaciones declaradas

- Los pesos de etapa, modalidad y carga son **supuestos razonables sin calibrar**. Con datos reales se calibrarían con seguimiento a egresados (hoja de ruta, fase 3).
- El aporte de una actividad depende solo de su tipo, no de su calidad.
- Las abreviaturas del mercado que no reconoce la taxonomía (K8s, ML, JS) quedan sin mapear (BIT-008).

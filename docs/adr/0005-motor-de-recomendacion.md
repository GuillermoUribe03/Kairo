# ADR-0005: Motor de recomendación determinista: requisitos desde el mercado, estrategias por etapa y coincidencia por cobertura

- **Estado:** Aceptado provisional (modo autónomo)
- **Fecha:** 2026-12-13    **Fase:** 4
- **Aprobado por el humano:** Pendiente
- **Pregunta del reto relacionada (B4):** 1, 2, 3, 4 y 5

## Contexto
B7 define las fórmulas de partida y exige que el motor sea determinista y explicable. Faltaba decidir: cómo convertir la frecuencia de una habilidad en un nivel requerido, cómo medir la coincidencia estudiante-oferta y cómo separar exploración de consolidación sin duplicar código.

## Opciones consideradas
### Opción A: Requisito = redondeo a 0,5 de 3 × frecuencia; coincidencia = misma fórmula de afinidad; Strategy por etapa
- Pros: una sola idea ("cuánto de lo pedido ya tienes") sirve para perfiles y ofertas; el redondeo a 0,5 coincide con los aportes de las asignaturas; cambiar de etapa es cambiar de estrategia.
- Contras: el factor 3 supone que una competencia pedida por todas las ofertas exige nivel avanzado.
- Costo: 1,5 h.
### Opción B: Requisitos fijados por expertos y similitud coseno para las ofertas
- Pros: el coseno es estándar en sistemas de recomendación.
- Contras: los requisitos a mano no siguen al mercado (pregunta 1 del reto); el coseno premia tener competencias que la oferta no pide y es más difícil de explicar a un estudiante.
- Costo: similar.

## Decisión
Opción A, con estas reglas explícitas en `backend/kairo/domain/reglas.py`:
- Umbral de frecuencia de 0,15: lo que piden menos del 15 % de las ofertas no se exige al perfil.
- Aporte de una actividad según su tipo: charla y mentoría 0,25; curso y reto 0,5; certificación 0,75; diplomado 1,0.
- **Exploración** (semestres 1 a 4): el cierre de brecha se promedia sobre todos los perfiles, solo se sugieren actividades cortas (charlas, mentorías, cursos o hasta 40 h), se reservan 2 cupos para encuentros con expertos y la lista se diversifica (cada actividad extra que favorece al mismo perfil pierde 25 %).
- **Consolidación** (semestre 5 en adelante): el cierre de brecha es cuánto sube la afinidad con el perfil objetivo; si no hay interés declarado, se usa el perfil más afín y se le dice al estudiante.
- Plan semanal: las sugerencias se acomodan en las horas disponibles; lo que pide más horas de las que hay va al intersemestral.

## Consecuencias
- Cada recomendación muestra su fórmula y sus factores ("Cómo se calculó") y frases en lenguaje natural ("Te sugerimos… porque…").
- Los pesos son supuestos razonables, no calibrados con datos reales: la hoja de ruta propone validarlos con seguimiento a egresados.

## Cómo explicarlo al jurado
"El perfil lo define el mercado: si el 80 % de las ofertas de datos pide SQL, el perfil exige 2,5 de 3 en bases de datos. La afinidad mide qué parte de eso ya tienes, y una actividad vale lo que te acerca, ajustado por tu etapa, tu modalidad y tu tiempo. Son cuatro números que se multiplican, y la pantalla los muestra."

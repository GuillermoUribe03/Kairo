# 04. Patrones de diseño y SOLID

Criterio: usar un patrón **solo si resuelve un problema real del MVP**. Al final están los que se evaluaron y no se usaron.

## Patrones usados

| Patrón | Dónde | Problema que resuelve | Cómo explicarlo en una frase |
|---|---|---|---|
| **Adapter** | `pipeline/adaptadores.py`: `AdaptadorAcademica`, `AdaptadorEncuestas`, `AdaptadorOfertaFormativa`, `AdaptadorEventos`, `AdaptadorMercadoLaboral`, `AdaptadorTaxonomia` | Cada fuente tiene su formato, envoltorio y paginación (dos estilos de paginación y envoltorio) | "Cada fuente habla su idioma; su adaptador la traduce al modelo interno" |
| **Factory** | `FabricaAdaptadores.crear_todos()` y `estrategia_para(etapa)` en `engine/estrategias.py` | Crear los adaptadores en el orden correcto (la taxonomía primero) y la estrategia según la etapa sin `if` repartidos | "Un solo lugar decide qué objeto crear" |
| **Pipeline / Chain of Responsibility** | `pipeline/pasos.py`: `PasoExtraer → PasoTransformar → PasoIntegrar → PasoRequisitosPerfil → PasoCargar → PasoHechosAnaliticos` | Pasos del ETL independientes, cronometrados y que comparten un `ContextoPipeline` | "Cada paso hace una cosa y le pasa el resultado al siguiente" |
| **Strategy** | `EstrategiaExploracion` y `EstrategiaConsolidacion` | La recomendación cambia por etapa: qué admite, cómo mide el cierre de brecha, pesos, diversidad y cupos de expertos | "Mismo recomendador, distinta forma de decidir según la etapa" |
| **Repository** | `repositories/repositorio.py`: `RepositorioKairo` (Protocol) y `RepositorioSQLite` | El motor y los servicios no saben de SQL; en pruebas se usa un catálogo hecho a mano | "Los datos se piden a una interfaz, no a una base de datos concreta" |
| **Facade (capa de servicios)** | `services/servicios.py`: un servicio por rol | Los endpoints son de 2 líneas; la privacidad (empresas) vive en un solo lugar | "Cada vista tiene un mostrador que le arma lo que necesita" |
| **Inyección de dependencias** | `api/dependencias.py` con `Depends` y `lru_cache` | Los servicios se crean una vez y se reemplazan en pruebas con `app.dependency_overrides` (`tests/test_api.py`) | "El endpoint pide un servicio; no lo construye" |
| **Value Object** | `domain/models.py` (dataclasses inmutables) | Evitar que un cálculo modifique por error al estudiante o al catálogo | "Los datos del dominio no cambian una vez creados" |

## SOLID

| Principio | Cómo se cumple | Ejemplo |
|---|---|---|
| **S**: responsabilidad única | Normalizar, validar, cargar, calcular y presentar están en módulos distintos | `normalizadores.py` solo limpia valores; `calidad.py` solo cuenta |
| **O**: abierto/cerrado | Una fuente nueva es un adaptador nuevo registrado en la fábrica; una etapa nueva es una estrategia nueva. No se toca el pipeline ni el recomendador | Agregar `api-egresados` = una clase + una línea |
| **L**: sustitución de Liskov | Cualquier `AdaptadorFuente` o `EstrategiaRecomendacion` funciona donde se espera la base | Las pruebas cambian estrategias sin cambiar el recomendador |
| **I**: interfaces pequeñas | `ClienteHTTP` solo exige `get`; `RepositorioKairo` solo `catalogo`, `estudiantes`, `tabla`, `tablas` | El pipeline acepta `TestClient` o `httpx.Client` |
| **D**: inversión de dependencias | El motor depende de `Catalogo` (datos de dominio), los servicios de `RepositorioKairo` (Protocol) | En pruebas, el motor recibe un catálogo construido en `conftest.py` |

## Reglas como datos

Todos los números que influyen en una recomendación (pesos de etapa, penalizaciones, umbrales, aportes por tipo) están en **`domain/reglas.py`**, con su justificación. Cambiar un peso no exige tocar la lógica, y el jurado puede leerlos en un solo archivo.

## Patrones evaluados y no usados

| Patrón | Por qué no |
|---|---|
| Observer / eventos | No hay actualizaciones en tiempo real en el MVP |
| Unit of Work | Una sola escritura por ejecución del pipeline (se recrea el almacén) |
| CQRS | Lectura y escritura ya están separadas por diseño: el pipeline escribe, la API solo lee |
| Microservicios reales | Las fuentes simuladas son sub-apps de un solo proceso: se ven como servicios independientes sin el costo de operarlos (ADR-0002) |
| ORM (SQLAlchemy) | pandas `to_sql` y consultas simples bastan; un ORM agrega una capa que no se usa |

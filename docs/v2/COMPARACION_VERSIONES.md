# Versión 1 (estable) frente a versión 2 (ingeniería de características)

Rama `mejora-dataset`. **No fusionada con `main`**: requiere aprobación de la estudiante.

## Recomendación
**Entregar la versión 1.** La versión 2 no mejora el cumplimiento estricto del requisito del dataset, que era la razón del experimento. Sí predice mejor, pero a cambio de un modelo más difícil de defender.

Considera la versión 2 solo si: (a) el docente confirma que acepta variables derivadas **y** (b) puedes explicar las interacciones por edificio sin ayuda.

## Requisito del dataset
| Recuento en la muestra | V1 | V2 |
|---|---|---|
| Registros | 43.920 | 43.920 |
| Numéricas originales presentes / que varían | 11 / 9 | 11 / 9 |
| Categóricas originales que varían (con identificadores) | 3 | 3 |
| Categóricas originales descriptivas | 1 | 1 |
| Numéricas generadas adicionales (además de las de v1) | 0 | 9 |
| Categóricas generadas descriptivas | 0 * | 8 |

\* V1 ya calculaba `estacion` y `fin_de_semana`, pero no las contaba como categóricas del dataset.

- Si el docente exige variables **originales**: **ninguna versión** lo cumple sin discusión.
- Si acepta **derivadas**: ambas pueden cumplir (v1 ya tiene derivadas del calendario); v2 lo hace con más holgura.

## Variables nuevas
**Originales:** las 16 columnas de ASHRAE, sin cambios. **Generadas en v2:**

| Numéricas | Categóricas |
|---|---|
| humedad relativa, temperatura − rocío, viento este, viento norte, temperatura media 24 h, cambio de temperatura, cambio de consumo, desviación 24 h, media semanal | franja horaria, tipo de día, estación, tamaño del edificio, confort térmico, cielo, lluvia, dirección del viento |

Todas usan información hasta la hora anterior (probado en `tests/test_mejora.py`). Varias son redundantes y no entran en la regresión: cambio de consumo, temperatura − rocío, tipo de día y tamaño.

## Resultados
| Regresión (prueba, 8.782 filas) | Persistencia | V1 | V2 |
|---|---|---|---|
| MAE (kWh) | 5,74 | 5,36 | **4,75** |
| RMSE (kWh) | 10,16 | 8,17 | **7,07** |
| R² | 0,965 | 0,977 | **0,983** |
| Variables | - | 25 | 78 |
| Edificios donde supera a la persistencia | - | 2 | 3 (empata en 746, pierde en 1316) |

| Validación dentro del entrenamiento | MAE |
|---|---|
| V1 | 5,619 |
| V1 + variables nuevas (sin interacciones) | 5,593 |
| V1 + interacciones por edificio | 4,809 |
| Todo (elegido) | 4,775 |

| Otros modelos | V1 | V2 |
|---|---|---|
| K-Means, silueta K=3 | 0,42 | sin cambio (ninguna variable nueva la mejora) |
| Q-Learning, recompensa diaria | **−5,99** | −6,32 |
| Q-Learning, demanda cubierta | 98,79 % | 98,76 % |
| Mejor heurística | −7,44 | −7,23 |

Los dos agentes superan a su heurística en 5 de 5 semillas. La desviación entre semillas es de unos 0,3 puntos, así que la diferencia entre agentes es pequeña.

## Comparación por criterio de la rúbrica
| Criterio | Mejor | Motivo |
|---|---|---|
| Repositorio | Igual | - |
| Dataset y preprocesamiento | V2, ligeramente | Más ingeniería de características; no cambia lo original |
| Fundamentos | Igual | - |
| Implementación | Igual | Ambas probadas |
| Evaluación y análisis | V2 | Menor error y comparación de conjuntos |
| Presentación | V1 | Más limpia; en v2 la mejora está en un anexo |
| Defensa | V1 | 25 variables frente a 78 con interacciones |

## Advertencias sobre la versión 2
1. La idea de las interacciones salió del diagnóstico hecho **después** de ver la prueba en v1. Su resultado en prueba es optimista como estimación independiente.
2. Casi toda la mejora la dan las interacciones, **no** las variables nuevas.
3. Un modelo con pesos por edificio no sirve para un edificio sin historial propio.
4. El conjunto con solo interacciones (53 variables) queda casi igual en validación y sería preferible por sencillez; no se evaluó en prueba porque no fue el elegido por la regla fijada.
5. V2 no está integrada en los notebooks 01-06 ni en la demostración: vive en el notebook 07 y en anexos.

## Alternativa no implementada
Hay 110 edificios en kWh con año de construcción y pisos (solo en los sitios 1 y 4). Otra muestra con ellos haría variar las **11 numéricas originales**, pero no añadiría categóricas y obligaría a repetir todo el proyecto. Es la única vía encontrada para el requisito numérico estricto.

## Si el docente pregunta por la versión 2
- **¿Qué son las interacciones?** Cada edificio tiene su propio peso para el consumo anterior y la hora. Es como ajustar la receta para cada cocina en lugar de usar una sola.
- **¿Creaste datos?** No. Son cálculos sobre columnas existentes.
- **¿Por qué no usarlas para cumplir el requisito?** Porque una variable derivada no cambia lo que el dataset trae.

## Dónde está cada cosa
| Contenido | Ruta |
|---|---|
| Experimento | `notebooks/07_mejora_variables.ipynb` |
| Código y pruebas | `src/mejora.py`, `tests/test_mejora.py` |
| Resultados y modelos | `results/v2/`, `models/v2/` |
| Documentos | `docs/v2/informe_final_v2.*`, `docs/v2/presentacion_v2.*` |
| Respaldo de la versión estable | rama `respaldo-v1-estable` |

Para reproducir: ejecutar los notebooks 01-05 y después el 07 (tarda más de 10 minutos).

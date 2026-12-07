# Auditoría final antes de la entrega

Fecha: 2026-12-07. Revisión contra las 7 páginas del documento oficial.

**Alcance de la independencia:** la auditoría la hizo el mismo asistente de IA que desarrolló el proyecto. Se contrastó con fuentes externas (Building Data Genome Project 2) y con ejecución desde cero, pero **no sustituye** la revisión de una persona.

## Veredicto
**Técnicamente preparado para la entrega, con dos consultas pendientes al docente** (reserva del dataset y requisito de variables) y la preparación de la defensa por parte de la estudiante. No se garantiza ninguna calificación.

## 1. Problemas encontrados

### Críticos (todos corregidos)
| # | Problema | Evidencia | Corrección |
|---|---|---|---|
| C1 | El clima se alineó aplicando horario de verano: quedaba desplazado 1 h gran parte del año | Coincidencia con BDG2 de solo 37 a 70 % por sitio | Desfase fijo; coincidencia 100 % en los 16 sitios. Se recalculó todo |
| C2 | Se afirmaba que los sitios 0 y 10 estaban en kBTU. El 10 está en kWh y el 7 (en MJ) no se había detectado | Razón Kaggle/BDG2: sitio 0 = 3,412; 7 = 3,6; 10 = 1,0 | Texto corregido y error declarado. Los 5 edificios elegidos dan 1,0 en el 100 % de las horas |

### Importantes
| # | Problema | Estado |
|---|---|---|
| I1 | En la muestra solo **9 numéricas varían**: year_built y floor_count tienen dato en un edificio. Se presentaban 11 sin aclararlo | Declarado en notebook, informe, diapositivas y defensa. **Requiere criterio del docente** |
| I2 | Categóricas: site_id y building_id son identificadores y equivalen entre sí en la muestra; la única descriptiva es primary_use | Declarado. **Requiere criterio del docente** |
| I3 | Con el filtro de sitios correcto, la regla habría elegido otros 3 edificios | Declarado. Se conserva la muestra para no cambiarla tras ver resultados |
| I4 | La pérdida en 3 edificios se explicaba con una hipótesis sin comprobar | Comprobada con validación dentro del entrenamiento: un modelo por edificio habría superado a la persistencia en los 5 |
| I5 | Faltaban «evidencias de ejecución», «tipos de datos» y «limitaciones del dataset» en el informe | Añadidos |
| I6 | La demostración solo ejecutaba Q-Learning; el documento pide demostrar los tres modelos | `python -m src.demo` ejecuta los tres |
| I7 | Se decía que en prueba se evaluaba todo, pero se anulan 16 lecturas en cero | Texto corregido; sensibilidad medida (la conclusión no cambia) |
| I8 | «K=3 está en la zona del codo»: el codo no es nítido | Texto corregido |
| I9 | El guion decía 15 minutos y sus tiempos suman unos 20 | Corregido, con versión de 12 minutos |
| I10 | La comparación de estrategias no explicaba por qué la recompensa es negativa ni cuántos días se descartaban | Desglose de la recompensa y 83 + 12 días descartados declarados |

### Menores (corregidos)
Referencias sin cursivas (APA); columnas constantes en blanco en la matriz de correlación; rótulos encimados en dos figuras; gráficos pequeños en diapositivas; figura de progreso sin aclarar que no es evaluación independiente; la demostración fallaba con fechas de entrenamiento; muestreo de la silueta sin declarar.

### Efecto de corregir C1 en los resultados
| Métrica | Antes | Después |
|---|---|---|
| Regresión, MAE (kWh) | 5,38 | 5,36 |
| Q-Learning, recompensa | −6,38 | −5,99 |
| Semillas que superan a la mejor regla | 4 de 5 | 5 de 5 |

Los cambios vienen de corregir los datos; no se modificó ningún modelo, hiperparámetro buscado, recompensa ni partición.

## 2. Comprobaciones superadas
- **Fuga de información:** retardos verificados contra la marca de tiempo; pruebas que alteran el futuro y no cambian el pasado; escalado, límites, percentiles y umbrales calculados con entrenamiento. Salvedades: las predicciones de los días de entrenamiento del agente son dentro de muestra, y la detección de valores congelados es retrospectiva (en la práctica solo afectó al entrenamiento).
- **Fórmulas y código:** regresión (ecuaciones normales con NumPy = scikit-learn), MAE, MSE, RMSE, R², distancia, inercia, silueta, actualización de Q (con caso terminal, probada) y recompensa (prueba nueva que la recalcula término a término).
- **Refuerzo:** estados, 3 acciones, recompensa, 24 h, restricciones y batería con efecto en las horas siguientes; 0 violaciones.
- **Referencias:** 3 libros comprobados en catálogos y editoriales. Los datos del artículo de resumen de la competición provienen de buscadores, no del PDF publicado.
- **Ortografía:** corrector de Word en español sobre el vocabulario de todos los textos; solo marcó nombres propios, términos en inglés y abreviaturas. No cubre gramática.
- **Visual:** informe (25 páginas) y diapositivas (23) revisados como imagen.
- **Repositorio público:** sin datos de Kaggle, credenciales, documento del docente ni datos de otros estudiantes.
- **Ejecución:** clon limpio y entorno nuevo: 6 notebooks, métricas coincidentes, 18 pruebas (17 y 1 omitida sin datos) y demostración. La verificación contra BDG2 se ejecutó una vez en esta computadora.

## 3. Rúbrica
| # | Criterio | Pts | Cumplimiento técnico | Evidencia | Pendiente o riesgo |
|---|---|---|---|---|---|
| 1 | Repositorio y commits | 10 | Alto | Estructura exigida, commits por etapa | Enviar el enlace al correo del docente. Historial concentrado en pocas horas |
| 2 | Dataset y preprocesamiento | 10 | Medio | Notebooks 01-02, informe §5-9 | Reserva del dataset, I1, I2, I3 |
| 3 | Fundamentos y matemáticas | 10 | Alto | Notebooks 03-05, informe §10-11 | - |
| 4 | Implementación reproducible | 15 | Alto | src/, tests/, clon limpio | Colab no probado |
| 5 | Evaluación y comparación | 10 | Alto | Validación temporal, intervalos, K=2..10, rejilla | Un año; prueba en otoño-invierno |
| 6 | Análisis e interpretación | 15 | Alto | Diagnóstico por edificio, desglose de recompensa | Resultados modestos, bien explicados |
| 7 | Presentación | 15 | Alto | 23 diapositivas | Tiempo asignado desconocido |
| 8 | Defensa oral | 15 | **No evaluable** | docs/defensa/ | Depende de la estudiante |

**Estimación orientativa:** en los criterios 1 a 7 (85 puntos), el material cubre a mi juicio alrededor del **85 a 95 %** de lo pedido, suponiendo que el docente acepte el dataset y la clasificación de variables. Si no los acepta, el criterio 2 se vería muy afectado. Es una apreciación, no una nota.

## 4. Limitaciones
Cinco edificios con series casi completas; un año; predicción a una hora con datos observados; no se sabe si los medidores aplican horario de verano; entorno energético simulado con pesos elegidos a mano; la regla de comparación no está optimizada; Google Colab sin probar.

## 5. Riesgos para la defensa
| Pregunta probable | Cómo responder |
|---|---|
| «¿Para qué sirve su regresión si repetir la hora anterior gana en 3 edificios?» | Mejora global pequeña pero real; causa comprobada; modelo por edificio como mejora |
| «Solo veo una variable categórica» | Explicar los identificadores y reconocer la limitación |
| «¿Dónde están sus 10 numéricas?» | 11 en el dataset unido, 9 con variación en la muestra |
| «¿Por qué 3 grupos si la silueta dice 2?» | Requisito del escenario, estabilidad e interpretación |
| «El agente no cubre más demanda que su regla» | Cierto: gana en desperdicio y costo |
| «¿Usó IA?» | Sí, está declarado. Hay que poder explicar cada decisión y modificar algo en vivo |

## 6. Acciones que requieren personas
**Docente:** (1) confirmar la reserva del dataset; (2) aceptar identificadores como categóricas; (3) aceptar que las variables numéricas se cuenten en el dataset unido; (4) indicar la duración de la exposición.

**Estudiante:** (1) hacer esas consultas **antes** de entregar; (2) enviar el enlace del repositorio; (3) leer los notebooks y ensayar la defensa y la demostración.

Si el docente no acepta el punto 2 o 3, la solución es construir otra muestra (edificios de más usos y con metadatos completos) y volver a ejecutar todo; hay 118 candidatos con año y pisos, concentrados en solo 3 sitios (uno de ellos en MJ).

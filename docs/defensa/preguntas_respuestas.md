# Preguntas y respuestas para la defensa

## Problema y datos
**¿Qué problema resuelve el proyecto?** Anticipar la demanda eléctrica de edificios y decidir cuánta energía suministrar sin dejar demanda sin atender ni desperdiciar.

**¿Por qué este dataset?** Tiene consumo real horario, clima y características de edificios, fuente identificable y suficientes registros y variables. Además exige preprocesamiento real.

**¿Cuántos registros tiene?** `train.csv`: 20.216.100 (12.060.910 de electricidad). Clima: 139.773. Edificios: 1.449.

**¿Cuántos usaste?** 43.920 (5 edificios × 8.784 horas de 2016). Tras limpiar y exigir historia completa quedan 42.566: 33.784 de entrenamiento y 8.782 de prueba.

**¿Qué variables categóricas hay?** `primary_use` es la categoría descriptiva; `site_id` y `building_id` son identificadores categóricos; `meter` queda constante al filtrar electricidad. Si el docente no acepta identificadores como categóricas, solo queda una descriptiva: hay que preguntárselo antes.

**¿Qué variables numéricas hay?** 11: meter_reading, square_feet, year_built, floor_count, air_temperature, cloud_coverage, dew_temperature, precip_depth_1_hr, sea_level_pressure, wind_direction, wind_speed. **Ojo:** year_built y floor_count solo tienen dato en un edificio, así que en la muestra varían 9.

**¿Por qué esos edificios?** Regla fija: series casi completas, en kWh, y el de consumo más cercano a la mediana de su tipo, en sitios distintos. Son 618 y 1048 (educación), 746 (oficina), 321 (servicios públicos) y 1316 (entretenimiento). No los elegí por sus resultados.

**¿Qué sesgo tiene eso?** Representan edificios bien medidos; no puedo generalizar a todos.

## Preprocesamiento
**¿Cómo trataste los nulos?** Clima: último valor conocido y, si no hay, mediana de entrenamiento. Consumo: nunca se imputa; las filas sin consumo o sin historia no se modelan. Año y pisos: mediana por uso, pero no entran en los modelos.

**¿Por qué no interpolar?** La interpolación usa el valor siguiente, que es información del futuro.

**¿Cómo trataste los atípicos?** Ceros (55) y valores congelados (78) como fallos. Picos extremos (4) solo en entrenamiento. Los demás atípicos son demanda real y se conservan.

**¿Qué problemas tenía el dataset?** Clima desfasado, sitios en otras unidades, muchos nulos en nubes y lluvia, ceros y lecturas congeladas.

**¿Cómo sabes que el clima estaba desfasado?** La temperatura máxima aparecía entre las 19 y 23 h en EE. UU. Lo comprobé contra Building Data Genome 2, de los mismos autores: restando las horas de cada sitio, el clima coincide al 100 %.

**¿Y el horario de verano?** Los autores no lo aplican al clima. No sé si los medidores lo aplican; es una limitación.

**¿Cómo comprobaste las unidades?** Dividiendo el consumo de Kaggle entre el de BDG2: sitio 0 da 3,412 (kBTU), sitio 7 da 3,6 (MJ) y los demás 1. Mis cinco edificios dan 1.

**¿Hubo errores en tu selección?** Sí: excluí el sitio 10, que sí está en kWh, y no excluí el 7. No afectó a las unidades de los elegidos, pero con el filtro correcto la regla habría escogido otros tres. Mantuve la muestra para no cambiarla después de ver resultados.

**¿Por qué codificar?** El modelo opera con números; one-hot evita inventar un orden entre tipos de edificio.

**¿Por qué estandarizar?** Para que las escalas no dominen las distancias de K-Means y para comparar coeficientes. La media y la desviación salen solo del entrenamiento.

**¿Qué es la fuga de información?** Usar al entrenar algo que no se tendría al predecir. La evité con partición por fechas, variables desplazadas, parámetros calculados solo con entrenamiento y pruebas automáticas que alteran el futuro y comprueban que el pasado no cambia.

**¿Cómo evitas el sobreajuste?** Modelos simples, validación temporal y comparación entrenamiento/prueba (MAE 5,46 y 5,36).

## Regresión lineal
**¿Qué son X e Y?** X: las 25 variables conocidas antes de la hora. Y: el consumo eléctrico de esa hora en kWh.

**¿Qué aprende?** Un intercepto y un peso por variable que minimizan el error cuadrático.

**¿Qué representan los coeficientes?** El cambio en la predicción al subir una variable (una desviación estándar), con las demás fijas. No es causalidad. El mayor es `consumo_h1`.

**¿Qué es el intercepto?** La predicción base (81,47 kWh) cuando las variables están en su promedio.

**¿Qué es la función de pérdida?** El error cuadrático medio, lo que se minimiza.

**¿Cómo se entrena?** Resolviendo las ecuaciones normales XᵀXβ = Xᵀy. Comprobé con NumPy que da lo mismo que scikit-learn.

**MAE, MSE, RMSE, R².** MAE 5,36 kWh: error medio. MSE 66,81: error cuadrático medio (en kWh²). RMSE 8,17 kWh: su raíz, castiga errores grandes. R² 0,977: proporción de variación explicada.

**¿El R² de 0,977 significa que es excelente?** No del todo. Incluye las diferencias de tamaño entre edificios. Por edificio va de 0,54 a 0,97, y la persistencia ya logra 0,965.

**¿Por qué separación cronológica?** En producción se predice el futuro; barajar dejaría aprender de horas posteriores.

**¿Por qué no gana en todos los edificios?** Es un solo modelo para comportamientos distintos. Lo comprobé con validación dentro del entrenamiento: un modelo por edificio habría superado a la persistencia en los cinco (el global perdía en 321, 746 y 1316). No cambié el modelo final porque ya había visto la prueba.

**¿La mejora global es significativa?** El intervalo del 95 % remuestreando días va de 0,08 a 0,64 kWh: es positiva pero pequeña.

**¿Quitaste datos difíciles de la prueba?** Anulé 16 lecturas en cero. Al incluir las evaluables, el MAE pasa a 5,38 frente a 5,76: la conclusión no cambia.

**¿Usas el clima del momento?** No, el de la hora anterior, observado. Para predecir más lejos harían falta pronósticos.

## K-Means
**¿Qué aprende?** Tres centros que representan tipos de hora según carga y cambio.

**¿Qué es un centroide?** El promedio de los puntos de su grupo.

**¿Qué es la distancia euclidiana?** La distancia en línea recta: raíz de la suma de las diferencias al cuadrado.

**¿Cómo se entrena?** Asignar y actualizar hasta converger, con 20 inicios distintos.

**¿Cómo elegiste K?** Codo, silueta, estabilidad y el objetivo del escenario. La silueta prefiere K=2 (0,54 frente a 0,42); elegí 3 y lo justifico por interpretación.

**¿Qué es el método del codo?** Mirar cuándo añadir grupos deja de reducir mucho la inercia. Aquí no hay un codo nítido.

**¿El K-Means del agente es el mismo?** No. El del notebook 04 usa carga y cambio por edificio; el del entorno es otro, de una variable (pronóstico total), solo para fijar los cortes bajo/medio/alto.

**¿Qué significa la silueta?** Compara la cercanía al propio grupo con la del grupo vecino, de −1 a 1. 0,42 es separación moderada.

**¿Cómo interpretaste los grupos?** Ordenando los centros por carga: baja (0,13), media (0,46), alta (0,90), y revisando hora, día y consumo.

**¿Por qué no usaste el consumo en kWh?** Habría separado edificios grandes de pequeños.

**¿Usaste PCA?** No hace falta: son dos variables y se grafican directamente.

## Q-Learning
**¿Qué es el aprendizaje por refuerzo?** Aprender a decidir probando, mediante recompensas y penalizaciones.

**Agente, estado, acción, recompensa.** Agente: quien decide el suministro. Estado: demanda pronosticada, batería, franja horaria y restricción. Acción: baja, media o alta. Recompensa: puntos según cobertura, déficit, desperdicio, costo y reserva final.

**¿Qué es la tabla Q?** 180 filas (estados) × 3 columnas (acciones) con la recompensa futura estimada.

**¿Qué aprende?** Qué acción conviene en cada estado.

**α, γ, ε.** α = 0,1: velocidad de corrección. γ = 0,95: peso del futuro. ε de 1 a 0,05: probabilidad de explorar.

**¿Exploración y explotación?** Probar algo al azar frente a usar lo que parece mejor.

**¿Cómo se actualiza?** Q ← Q + α[r + γ·máx Q(s′) − Q]. En la última hora no hay término futuro.

**¿Cómo funcionan las recompensas?** +1 si no falta energía; menos 10 × déficit, 2 × desperdicio y tarifa × suministro, divididos por la demanda media (402 kWh). Al final, 0,9 × (reserva − media batería).

**¿Qué pasa si distribuye poco?** La batería cubre la falta; si no alcanza, queda demanda insatisfecha y se penaliza fuerte.

**¿Y si distribuye demasiado?** Carga la batería; lo que no cabe se desperdicia, se penaliza y además se pagó.

**¿Qué consecuencias futuras tiene?** La reserva: gastar la batería por la mañana deja sin respaldo en las horas de mayor demanda.

**¿Por qué la recompensa es negativa?** El costo resta unos 25 puntos al día a cualquier estrategia. Importa comparar.

**¿Recompensa, demanda cubierta y costo dicen lo mismo?** No. La estrategia fija media es la más barata porque entrega menos, y es la peor en cobertura. La recompensa combina las tres cosas con pesos que yo elegí.

**¿Usaste todos los días?** No: descarté los que tenían alguna hora sin dato (83 de entrenamiento y 12 de prueba).

**¿Por qué 180 estados?** Suficientes para distinguir situaciones y pocos para visitarlos muchas veces (146 se visitaron).

**¿Cómo elegiste los hiperparámetros?** Probé combinaciones en días de validación tomados del entrenamiento, no en prueba.

**¿Es mejor que una regla simple?** En recompensa sí (−6,0 frente a −7,4, las 5 semillas), por desperdiciar y gastar menos. En demanda cubierta no (98,79 % frente a 98,84 %). Y mi regla no está optimizada.

**¿Por qué no Q-Learning directo sobre el CSV?** El CSV no reacciona a las decisiones. Hace falta un entorno donde la acción cambie el estado siguiente.

**¿Qué datos son reales y qué es simulado?** Real: consumo y, derivado de él, el pronóstico. Simulado: niveles de suministro, batería, tarifas, restricciones, recompensas y que los edificios compartan recursos.

## Integración y cierre
**¿Por qué tres algoritmos?** Responden cuánto, qué patrón y qué hacer.

**¿Cómo se complementan?** El pronóstico y los umbrales de K-Means forman parte del estado del agente.

**¿Cuál es el mejor?** No se comparan entre sí: tienen objetivos y métricas distintas.

**¿Limitaciones?** Cinco edificios, un año, prueba solo en otoño-invierno, horizonte de una hora y simulación no validada.

**¿Qué mejorarías?** Modelo por edificio, más datos, horizonte de 24 h, feriados, estados más finos y batería realista.

**¿Usaste inteligencia artificial?** Sí, como asistente para desarrollar el código y los documentos. (Responde con sinceridad y demuestra que entiendes cada decisión.)

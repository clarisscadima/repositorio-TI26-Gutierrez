# Guion de defensa

Duración completa: unos **20 minutos** más la demostración (el documento oficial no fija el tiempo; confírmalo).
**Versión de 12 minutos:** resume en una frase las diapositivas 3, 4, 6, 9, 11, 14 y 21, y muestra la 18 sin detenerte.
No lo memorices palabra por palabra: entiende la idea de cada diapositiva y cuéntala con tus palabras.

**1. Portada** (20 s)
"Buenos días. Soy Bricely Clariss Gutierrez Cadima y presento el escenario 6: predicción de demanda de electricidad."
→ *Empiezo por el problema.*

**2. El problema** (45 s)
"La electricidad se debe entregar cuando se consume. Si entrego poco, alguien se queda sin energía; si entrego mucho, la desperdicio. Además, si tengo una batería, lo que hago ahora afecta lo que podré hacer después."
→ *De ahí salen tres objetivos.*

**3. Objetivos** (30 s)
"Predecir cuánto se consumirá, descubrir niveles de demanda y aprender a decidir cuánto suministrar."
→ *Cada objetivo tiene su algoritmo.*

**4. Solución propuesta** (45 s)
"La regresión lineal pronostica. K-Means separa niveles de demanda. Q-Learning decide. Se conectan: el agente mira el pronóstico de la regresión, nunca la demanda real, y usa cortes obtenidos con un segundo K-Means, aplicado solo al pronóstico."
Ejemplo: "Es como una tienda: primero calculo cuánto venderé, luego clasifico el día como flojo, normal o fuerte, y con eso decido cuánto pedir."
→ *Veamos los datos.*

**5. Dataset** (60 s)
"Uso ASHRAE Great Energy Predictor III, de Kaggle: 20,2 millones de lecturas y 1.449 edificios. Trabajo solo con electricidad y con 5 edificios completos durante 2016: 43.920 registros horarios. Elegí el edificio más típico de cada tipo de uso, en sitios distintos."
Si preguntan por las categóricas: primary_use, site_id y building_id (identificadores). Reconoce que año y pisos casi no tienen dato en la muestra.
→ *Con esos datos construyo las variables.*

**6. Variables** (45 s)
"Y es el consumo de la hora. X es lo que ya sé antes de esa hora: consumos anteriores, calendario, clima de la hora previa y características del edificio. Son 25 variables."
→ *Antes de modelar, exploré.*

**7. Análisis exploratorio** (60 s)
"Cada edificio tiene su ritmo. El educativo 1048 sube mucho al mediodía; el de entretenimiento, por la noche. Los laborables consumen más que el fin de semana."
→ *También encontré problemas que había que corregir.*

**8. Preprocesamiento** (75 s)
"Tres hallazgos: el clima venía desfasado respecto al consumo; hay sitios medidos en otras unidades; y había ceros y lecturas congeladas. Resté las horas de desfase de cada sitio, comprobé que mis cinco edificios están en kWh y marqué los fallos como nulos, sin inventar consumo. La regla de oro: para la hora t solo uso lo conocido hasta t−1. Entreno hasta el 18 de octubre y pruebo después."
Ejemplo de fuga: "Sería como estudiar con las respuestas del examen."
→ *Primer algoritmo.*

**9. Regresión lineal: fundamentos** (60 s)
"La predicción es una suma: un valor base más cada variable multiplicada por su peso. Entrenar es encontrar los pesos que hacen mínimo el promedio de los errores al cuadrado."
Ejemplo: "Como el precio de un taxi: tarifa base más un tanto por kilómetro."
→ *¿Qué tan bien predice?*

**10. Regresión: resultados** (75 s)
"En prueba se equivoca en promedio 5,36 kWh y su R² es 0,977. Repetir la hora anterior se equivoca 5,74. Mejora un 6,6 %: poco, pero no es casualidad. En 3 de los 5 edificios repetir la hora anterior es mejor. Lo investigué con datos de entrenamiento: con un modelo por edificio habría ganado en los cinco. No cambié el modelo después de ver la prueba."
→ *Segundo algoritmo.*

**11. K-Means: fundamentos** (45 s)
"No le doy respuestas. Coloca centros, asigna cada hora al más cercano, mueve cada centro al promedio de su grupo y repite."
Ejemplo: "Ordenar ropa sin etiquetas, juntando lo que se parece."
→ *¿Cuántos grupos?*

**12. K-Means: cuántos grupos** (60 s)
"Probé de 2 a 10. La silueta, que mide qué tan separados están, prefiere 2. Elegí 3 porque el escenario pide bajo, medio y alto, sigue siendo estable y se interpreta bien. El codo no es claro. Lo digo claramente: es una decisión mía, apoyada en parte por los datos."
→ *Estos son los tres grupos.*

**13. K-Means: resultados** (45 s)
"Bajo: cerca del mínimo del edificio, sobre todo noches. Medio: parecido al promedio del día. Alto: cerca del máximo, en horas de actividad. Las etiquetas las puse después, mirando los centros."
→ *Tercer algoritmo, el que decide.*

**14. Aprendizaje por refuerzo** (45 s)
"Como el niño que aprende que al terminar la tarea puede ver televisión. El agente prueba, recibe puntos y con el tiempo repite lo que le conviene."
→ *Para eso construí un entorno.*

**15. Diseño del entorno** (60 s)
"La demanda es real: la suma de los cinco edificios. La batería, las tarifas y las restricciones son simuladas. Aclaro que esos edificios no comparten una red: es un supuesto de la simulación."
→ *¿Qué ve y qué hace el agente?*

**16. Estados, acciones y recompensas** (60 s)
"Ve cuatro cosas: demanda pronosticada, nivel de batería, franja horaria y si hay restricción: 180 situaciones. Puede suministrar poco, medio o mucho. Gana un punto si cubre la demanda y pierde por lo que falta, lo que sobra y el costo. Faltar pesa cinco veces más que sobrar."
→ *Así aprende de esos puntos.*

**17. Actualización de Q** (75 s)
"La tabla Q es una libreta: para cada situación y acción, cuántos puntos espero. Después de actuar corrijo la nota un 10 % hacia lo que realmente pasó más lo que espero después. Por ejemplo: tenía 2, recibí 1 y lo mejor siguiente vale 4; queda en 2,28."
→ *Veamos si aprendió.*

**18. Aprendizaje progresivo** (45 s)
"Al principio explora al azar y le va mal. A medida que ε baja usa lo aprendido y la recompensa sube."
→ *En un día concreto.*

**19. Antes y después** (60 s)
"Mismo día, mismas condiciones: pasa de −60,6 a −21,0 puntos y hay mucha menos demanda sin atender. Es un día difícil, con 7 horas de restricción, por eso queda muy por debajo del promedio de −6."
(Aquí puede ir la demostración: ver `demostracion.md`.)
→ *Y en todos los días de prueba.*

**20. Comparación de estrategias** (60 s)
"En 62 días nuevos el agente promedia −6,0; sin entrenar, −24,3. Supera a la aleatoria y a las fijas. Frente a una regla sencilla, −7,4, la ventaja es modesta aunque las 5 repeticiones la superan: desperdicia y gasta menos, pero no cubre más demanda."
→ *¿Cuál es el mejor de los tres?*

**21. Los tres modelos** (45 s)
"No compiten: responden preguntas distintas y se miden distinto. No tiene sentido comparar kWh de error con puntos de recompensa."
→ *Cierro.*

**22. Conclusiones y limitaciones** (60 s)
"La hora anterior es el mejor predictor; la demanda alta depende de la actividad; el agente aprende, aunque una buena regla compite. Limitaciones: pocos edificios, un año y un entorno simulado."

**23. Referencias y preguntas**
"Gracias. El código está en GitHub y se desarrolló con asistencia de inteligencia artificial. Quedo atenta a sus preguntas."

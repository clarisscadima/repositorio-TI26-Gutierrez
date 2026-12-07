# Seguimiento del proyecto

## Estado actual
Todas las etapas de desarrollo completadas. Quedan acciones que dependen de la estudiante (ver al final).

## Etapas completadas
1-2 seguimiento · 3-4 validación y muestreo · 5 EDA · 6 preprocesamiento · 7 regresión · 8 K-Means · 9-11 entorno y Q-Learning · 12 comparación · 13-14 pruebas y correcciones · 15 informe · 16 presentación · 17 defensa · 18 README · 19 auditoría · 20 push final.

## Decisiones técnicas
- Sitios 0 y 10 excluidos: registran en kBTU (Miller et al., 2020, Scientific Data, tabla 4).
- Clima convertido de UTC a hora local con las zonas horarias de Building Data Genome Project 2.
- Muestra: edificios 618, 1048 (educación), 746 (oficina), 321 (servicios públicos), 1316 (entretenimiento); 43.920 registros.
- Partición cronológica: prueba desde 2016-10-19.
- Predictoras con clima de la hora anterior (evita usar información futura).
- K-Means sobre carga normalizada y cambio frente a 24 h; K=3 por interpretación (silueta favorece K=2).
- Q-Learning: 180 estados, 3 acciones, 10.000 episodios, α=0,1, γ=0,95 (elegidos en validación).

## Resultados reales
- Regresión (prueba): MAE 5,38 · RMSE 8,18 · R² 0,977. Persistencia: 5,74 · 10,16 · 0,965.
- K-Means: silueta 0,42 (prueba 0,40), estabilidad 0,97.
- Q-Learning (prueba): −6,38 frente a −7,35 (mejor heurística) y −24,21 (sin entrenar); 4 de 5 semillas superan la heurística.

## Pruebas ejecutadas
13 pruebas con pytest; seis notebooks en un clon limpio con entorno nuevo (métricas idénticas); segunda ejecución final (única diferencia: 16.º dígito de un umbral de K-Means); `python -m src.demo`.

## Errores encontrados y soluciones
- Clima desalineado con el consumo → conversión de zona horaria.
- Demostración con restricciones distintas a la figura → misma semilla que el notebook.
- Ejemplo de actualización de Q mostraba el máximo posterior → se captura antes de actualizar.
- Índice del informe desbordado → solo títulos de primer nivel.

## Limitaciones
Cinco edificios, un año, horizonte de una hora, entorno simulado, Colab no probado. La regresión no supera a la persistencia en 3 edificios.

## GitHub
Rama `main` de `clarisscadima/repositorio-TI26-Gutierrez`. Historial: `git log --oneline` (primer commit 8147b1e).

## Próximas actividades (estudiante)
1. Enviar el enlace del repositorio al docente.
2. Confirmar la reserva del dataset y el criterio de variables categóricas.
3. Leer notebooks y material de defensa; ensayar la demostración.

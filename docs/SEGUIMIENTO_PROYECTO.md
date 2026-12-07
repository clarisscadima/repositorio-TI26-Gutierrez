# Seguimiento del proyecto

## Estado actual
Todas las etapas de desarrollo completadas. Quedan acciones que dependen de la estudiante (ver al final).

## Etapas completadas
1-2 seguimiento · 3-4 validación y muestreo · 5 EDA · 6 preprocesamiento · 7 regresión · 8 K-Means · 9-11 entorno y Q-Learning · 12 comparación · 13-14 pruebas y correcciones · 15 informe · 16 presentación · 17 defensa · 18 README · 19 auditoría · 20 push final.

## Decisiones técnicas
- Clima: desfase fijo por sitio (sin horario de verano), verificado al 100 % contra Building Data Genome Project 2.
- Unidades: sitio 0 en kBTU y 7 en MJ. La muestra se filtró excluyendo 0 y 10 (error declarado); los 5 edificios están en kWh.
- Muestra: edificios 618, 1048 (educación), 746 (oficina), 321 (servicios públicos), 1316 (entretenimiento); 43.920 registros.
- Partición cronológica: prueba desde 2016-10-19. Predictoras con clima de la hora anterior.
- K-Means sobre carga y cambio frente a 24 h; K=3 por interpretación (silueta favorece K=2).
- Q-Learning: 180 estados, 3 acciones, 10.000 episodios, α=0,1, γ=0,95 (elegidos en validación).

## Resultados reales
- Regresión (prueba): MAE 5,36 · RMSE 8,17 · R² 0,977. Persistencia: 5,74 · 10,16 · 0,965.
- K-Means: silueta 0,42 (prueba 0,40), estabilidad 0,97.
- Q-Learning (prueba): −5,99 frente a −7,44 (mejor heurística) y −24,34 (sin entrenar); 5 de 5 semillas superan la heurística.

## Pruebas ejecutadas
18 pruebas con pytest; seis notebooks en un clon limpio con entorno nuevo (métricas coincidentes); `python -m src.demo` (tres modelos).

## Auditoría (2026-12-07)
Ver `docs/AUDITORIA_FINAL.md`: 2 problemas críticos corregidos (alineación horaria y unidades).

## Limitaciones
Cinco edificios, un año, horizonte de una hora, entorno simulado, Colab no probado, 9 numéricas con variación en la muestra. La regresión no supera a la persistencia en 3 edificios.

## GitHub
Rama `main` de `clarisscadima/repositorio-TI26-Gutierrez`. Historial: `git log --oneline` (primer commit 8147b1e).

## Próximas actividades (estudiante)
1. Enviar el enlace del repositorio al docente.
2. Confirmar con el docente la reserva del dataset, el criterio de categóricas y numéricas y la duración.
3. Leer notebooks y material de defensa; ensayar la demostración.

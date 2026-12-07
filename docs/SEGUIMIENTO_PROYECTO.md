# Seguimiento del proyecto

## Estado actual
En desarrollo: etapas 3 y 4.

## Completado antes de esta etapa
- Repositorio, autenticación y primer commit `8147b1e`.
- Descarga y descompresión de `train.csv`, `weather_train.csv`, `building_metadata.csv` en `data/raw/`.
- Inspección inicial: train 20.216.100×4; weather 139.773×9; building 1.449×6; electricidad 12.060.910 registros, 1.413 edificios, año 2016.

## Decisiones técnicas
- Unidades: según Miller et al. (2020, Scientific Data, tabla 4) los sitios 0 y 10 registran en kBTU; se excluyen de la muestra.
- Zona horaria: el clima del archivo de Kaggle está en UTC. Evidencia: la temperatura media máxima cae entre las 19 y 23 h en los sitios de EE. UU. y a las 14 h en los europeos, lo que coincide con las zonas horarias publicadas en los metadatos de Building Data Genome Project 2.

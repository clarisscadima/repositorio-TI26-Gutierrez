# Predicción de demanda de electricidad

Proyecto de Machine Learning (LI22) · Universidad del Valle · Ingeniería en Sistemas Informáticos
**Estudiante:** Bricely Clariss Gutierrez Cadima · **Escenario N.º 6**

Tres enfoques sobre datos reales de edificios:

| Enfoque | Algoritmo | Pregunta |
|---|---|---|
| Supervisado | Regresión lineal múltiple | ¿Cuánto se consumirá la próxima hora? |
| No supervisado | K-Means | ¿Qué niveles de demanda existen? |
| Por refuerzo | Q-Learning (manual, NumPy) | ¿Cuánta energía conviene suministrar? |

## Objetivos
Estimar la demanda eléctrica, describir sus patrones y aprender a distribuir recursos en un entorno simulado, con datos reales, sin fuga de información y de forma reproducible.

## Dataset
[ASHRAE – Great Energy Predictor III](https://www.kaggle.com/competitions/ashrae-energy-prediction/data) (Kaggle).
Muestra: 43.920 registros horarios de 2016 (5 edificios, solo electricidad), 16 columnas originales.
**Los datos no se incluyen en el repositorio** por las reglas de la competición.

## Resultados principales
| Modelo | Resultado en prueba | Referencia |
|---|---|---|
| Regresión lineal | MAE 5,36 kWh · RMSE 8,17 · R² 0,977 | Persistencia: 5,74 · 10,16 · 0,965 |
| K-Means (K=3) | Silueta 0,42 (prueba 0,40) · estabilidad 0,97 | K=2: silueta 0,54 |
| Q-Learning | Recompensa −5,99/día · 98,8 % de demanda cubierta | Mejor heurística: −7,44 · 98,8 % |

Lectura honesta: la regresión **no** supera a la persistencia en 3 de los 5 edificios, la silueta favorece K=2 y la ventaja del agente sobre una regla sencilla es modesta (por menos desperdicio y costo, no por más cobertura). Ver [auditoría](docs/AUDITORIA_FINAL.md).

## Requisitos e instalación
Python 3.11.

```powershell
git clone https://github.com/clarisscadima/repositorio-TI26-Gutierrez.git
cd repositorio-TI26-Gutierrez
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Tecnologías: pandas, NumPy, Matplotlib, Seaborn, scikit-learn, Jupyter, joblib, pytest.

## Descarga de los datos
1. Con tu cuenta de Kaggle, acepta las [reglas de la competición](https://www.kaggle.com/competitions/ashrae-energy-prediction/rules).
2. Inicia sesión y descarga:

```powershell
kaggle auth login
kaggle competitions download -c ashrae-energy-prediction -f train.csv -p data/raw
kaggle competitions download -c ashrae-energy-prediction -f weather_train.csv -p data/raw
kaggle competitions download -c ashrae-energy-prediction -f building_metadata.csv -p data/raw
```

3. Descomprime los `.zip` dentro de `data/raw/`. Deben quedar `train.csv`, `weather_train.csv` y `building_metadata.csv`.

## Ejecución
Ejecuta los notebooks **en orden** (cada uno usa lo que generan los anteriores):

1. `notebooks/01_EDA.ipynb`
2. `notebooks/02_preprocessing.ipynb`
3. `notebooks/03_supervised_model.ipynb`
4. `notebooks/04_unsupervised_model.ipynb`
5. `notebooks/05_reinforcement_learning.ipynb`
6. `notebooks/06_model_comparison.ipynb`

```powershell
python -m pytest -q                     # pruebas
python -m src.demo                      # los tres modelos en vivo
```

Opcional: `python -m src.verificar_fuentes CARPETA` contrasta unidades y desfase horario con Building Data Genome 2.

Semilla 42. En un clon limpio, con las versiones de `requirements.txt`, las métricas de `results/metrics/` se reprodujeron exactamente.

### Google Colab
Abre el notebook desde GitHub; la primera celda clona el repositorio en `/content`. Después sube los tres CSV a `/content/repositorio-TI26-Gutierrez/data/raw/` y ejecuta en orden en la misma sesión. Colab puede traer otras versiones de las librerías; **no se ha probado en Colab**.

## Estructura
```
data/        raw/ (no publicado) y processed/ (se genera)
notebooks/   los seis notebooks, con sus salidas
src/         carga, preprocesamiento, entorno, Q-Learning, demostración
tests/       pruebas automáticas
models/      regresión, K-Means y tabla Q
results/     figuras y métricas
docs/        informe, presentación, defensa y seguimiento
```

* Informe: `docs/informe_final.pdf` (y `.docx`)
* Presentación: `docs/presentacion.pdf` (y `.pptx`)
* Defensa: `docs/defensa/`
* Para regenerar documentos: `python docs/generar_informe.py`, `python docs/generar_presentacion.py` y `docs/exportar_pdf.ps1` (Windows con Microsoft Office).

## Limitaciones
Cinco edificios con series casi completas y un solo año; prueba solo en otoño-invierno; predicción a una hora con datos observados; no se sabe si los medidores aplican horario de verano; year_built y floor_count casi no tienen dato en la muestra; el filtro de sitios tuvo un error documentado que no afecta a las unidades de los edificios elegidos; el entorno de refuerzo es una simulación, no una red eléctrica real.

## Asistencia de inteligencia artificial
El código, los análisis y los documentos se desarrollaron **con asistencia de un asistente de inteligencia artificial (Claude Code)** a partir de las especificaciones de la estudiante, quien es responsable de revisarlos, comprenderlos y defenderlos.

## Referencias
* Géron, A. (2022). *Hands-on machine learning with Scikit-Learn, Keras, and TensorFlow* (3rd ed.). O'Reilly Media.
* James, G., Witten, D., Hastie, T., Tibshirani, R., & Taylor, J. (2023). *An introduction to statistical learning: With applications in Python*. Springer.
* Sutton, R. S., & Barto, A. G. (2018). *Reinforcement learning: An introduction* (2nd ed.). MIT Press.
* Howard, A., Balbach, C., Miller, C., Haberl, J., Gowri, K., & Dane, S. (2019). *ASHRAE – Great Energy Predictor III*. Kaggle.
* Miller, C., Kathirgamanathan, A., et al. (2020). The Building Data Genome Project 2. *Scientific Data, 7*, 368. https://doi.org/10.1038/s41597-020-00712-x

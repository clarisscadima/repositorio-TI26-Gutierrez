# Demostración práctica (5 a 7 minutos)

No necesita internet, ni volver a descargar datos, si antes ya ejecutaste los notebooks en tu computadora.

## El día anterior
1. Abre en Visual Studio Code la carpeta `repositorio-TI26-Gutierrez`.
2. En cada notebook elige el kernel **Python 3.11 (ti26)** (arriba a la derecha, *Select Kernel*).
3. Ejecuta **Run All** en los notebooks 01 → 06, en orden (en total, pocos minutos).
4. Comprueba que existen `data/processed/datos_modelo.csv` y `data/processed/predicciones.csv`.
5. Prueba el comando del agente (abajo).

## En la exposición
Deja los notebooks ya ejecutados: basta con mostrar las salidas.

| Orden | Archivo | Qué mostrar | Qué decir |
|---|---|---|---|
| 1 | `notebooks/02_preprocessing.ipynb` | Comprobación de `consumo_h1` y `consumo_h24` | "No uso información futura." |
| 2 | `notebooks/03_supervised_model.ipynb` | Tabla de métricas (§5) y semana del edificio 1048 (§7) | MAE 5,36 frente a 5,74; no gana en todos |
| 3 | `notebooks/04_unsupervised_model.ipynb` | Codo/silueta (§3) y gráfico de grupos (§4) | K=2 es más nítido; K=3 por interpretación |
| 4 | `notebooks/05_reinforcement_learning.ipynb` | "Un paso de interacción" (§5), curva (§7), tabla de estrategias (§8) | Observa → decide → recibe → aprende |
| 5 | Terminal | **Los tres modelos ejecutados en vivo** | El documento pide demostrar la ejecución |

## Ejecución en vivo de los tres modelos
En el terminal de VS Code (*Terminal → New Terminal*):

```powershell
C:\Users\ASUS\.venvs\ti26\Scripts\python.exe -m src.demo --modelo regresion
C:\Users\ASUS\.venvs\ti26\Scripts\python.exe -m src.demo --modelo kmeans
C:\Users\ASUS\.venvs\ti26\Scripts\python.exe -m src.demo --modelo qlearning --pausa 0.3
```

Cargan los modelos guardados y calculan en ese momento, para el día 2016-10-28:
* **Regresión:** MAE 5,36 en toda la prueba y real frente a predicción cada 3 horas.
* **K-Means:** los tres centroides y el grupo asignado a cada hora.
* **Q-Learning:** **antes −60,62, después −20,99**, y el cálculo de una actualización de Q.
Señala una fila y léela: estado, acción, demanda, suministro, reserva, déficit y recompensa.
Para otro día añade `--fecha 2016-11-15`. Si no hay datos completos de esa fecha, el programa lo avisa.

## Si algo falla
| Problema | Solución rápida |
|---|---|
| `ModuleNotFoundError: src` | Ejecuta desde la carpeta raíz del proyecto |
| `FileNotFoundError: predicciones.csv` | Ejecuta los notebooks 01, 02 y 03 |
| No aparece el kernel | `python -m ipykernel install --user --name ti26 --display-name "Python 3.11 (ti26)"` |
| `FileNotFoundError: train.csv` | Los datos van en `data/raw/` (ver README) |
| No hay tiempo o falla la computadora | Usa las diapositivas 18 a 20 y los notebooks vistos en GitHub, que ya incluyen las salidas |

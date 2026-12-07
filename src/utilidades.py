"""Estilo de gráficos, guardado de figuras y métricas, y carga de datos procesados."""
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from . import config as C


def estilo():
    sns.set_theme(style="whitegrid", context="notebook", palette="colorblind")
    plt.rcParams.update({"figure.dpi": 90, "savefig.dpi": 200, "axes.titleweight": "bold"})
    pd.set_option("display.max_columns", 30)
    np.random.seed(C.SEMILLA)


def guardar_figura(nombre):
    C.FIGURAS.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(C.FIGURAS / f"{nombre}.png", bbox_inches="tight")
    plt.show()


def guardar_metricas(nombre, datos):
    C.METRICAS.mkdir(parents=True, exist_ok=True)
    with open(C.METRICAS / f"{nombre}.json", "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2, default=lambda o: o.item())


def leer_metricas(nombre):
    with open(C.METRICAS / f"{nombre}.json", encoding="utf-8") as f:
        return json.load(f)


def leer_procesados():
    return pd.read_csv(C.PROCESADOS / "datos_modelo.csv", parse_dates=["timestamp"])


def metricas_regresion(real, pred):
    mse = mean_squared_error(real, pred)
    return {"MAE": float(mean_absolute_error(real, pred)), "MSE": float(mse),
            "RMSE": float(np.sqrt(mse)), "R2": float(r2_score(real, pred))}

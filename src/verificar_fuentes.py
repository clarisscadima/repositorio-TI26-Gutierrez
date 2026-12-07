"""Contrasta los datos de Kaggle con Building Data Genome Project 2 (publicado por los mismos autores).

Verifica (1) el desfase horario del clima y (2) las unidades del consumo por sitio.
Descargar antes, de https://github.com/buds-lab/building-data-genome-project-2 (archivos Git LFS):
data/metadata/metadata.csv, data/weather/weather.csv y data/meters/raw/electricity.csv.

    python -m src.verificar_fuentes CARPETA_CON_LOS_TRES_CSV
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import config as C
from . import datos, utilidades as U


def main(carpeta):
    carpeta = Path(carpeta)
    meta = pd.read_csv(carpeta / "metadata.csv").dropna(subset=["building_id_kaggle"])
    sitios = meta.drop_duplicates("site_id_kaggle").set_index("site_id_kaggle")["site_id"]

    clima_bdg = pd.read_csv(carpeta / "weather.csv", parse_dates=["timestamp"])
    clima = datos.cargar_clima()
    coincidencia = {}
    for etiqueta, tabla in (("sin_corregir", clima), ("corregido", datos.clima_a_hora_local(clima))):
        for k, nombre in sitios.items():
            a = clima_bdg[clima_bdg["site_id"] == nombre].set_index("timestamp")["airTemperature"]
            b = tabla[tabla["site_id"] == k].set_index("timestamp")["air_temperature"]
            j = pd.concat([a, b], axis=1, join="inner").loc["2016"].dropna()
            coincidencia.setdefault(int(k), {})[etiqueta] = float(
                np.isclose(j.iloc[:, 0], j.iloc[:, 1], atol=0.05).mean())

    columnas = pd.read_csv(carpeta / "electricity.csv", nrows=0).columns
    muestra = [618, 1048, 746, 321, 1316]
    elegidos = pd.concat([meta[meta["building_id"].isin(columnas)].groupby("site_id_kaggle").head(4),
                          meta[meta["building_id_kaggle"].isin(muestra)]]).drop_duplicates("building_id")
    bdg = pd.read_csv(carpeta / "electricity.csv", parse_dates=["timestamp"],
                      usecols=["timestamp"] + elegidos["building_id"].tolist()).set_index("timestamp")
    kaggle, _ = datos.cargar_electricidad()
    por_sitio, por_muestra = {}, {}
    for _, fila in elegidos.iterrows():
        bid = int(fila["building_id_kaggle"])
        k = kaggle[kaggle["building_id"] == bid].set_index("timestamp")["meter_reading"].astype(float)
        j = pd.concat([bdg[fila["building_id"]], k], axis=1, join="inner").dropna()
        j = j[j.iloc[:, 0] > 0]
        if len(j):
            razon = float((j.iloc[:, 1] / j.iloc[:, 0]).median())
            por_sitio.setdefault(int(fila["site_id_kaggle"]), []).append(round(razon, 3))
            if bid in muestra:
                por_muestra[bid] = {"razon": round(razon, 4), "horas_iguales": float(
                    np.isclose(j.iloc[:, 0], j.iloc[:, 1], rtol=1e-3).mean())}

    resultado = {"clima_coincidencia": coincidencia, "razon_kaggle_bdg2_por_sitio": por_sitio,
                 "muestra": por_muestra, "desfase_horas": C.DESFASE_CLIMA}
    U.guardar_metricas("verificacion_fuentes", resultado)
    print("Clima corregido, coincidencia mínima:", min(v["corregido"] for v in coincidencia.values()))
    print("Razón por sitio:", {k: sorted(set(v)) for k, v in sorted(por_sitio.items())})
    print("Muestra:", por_muestra)


if __name__ == "__main__":
    main(sys.argv[1])

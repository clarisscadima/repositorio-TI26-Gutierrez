"""Limpieza y creación de variables sin usar información del futuro.

Regla general: para predecir la hora t solo se usa lo conocido al terminar la hora t-1.
Todo lo que se "aprende" (medianas, límites, escalas) se calcula con el entrenamiento.
"""
import numpy as np
import pandas as pd

from . import config as C

CLIMA = ["air_temperature", "cloud_coverage", "dew_temperature", "precip_depth_1_hr",
         "sea_level_pressure", "wind_direction", "wind_speed"]
ESTACIONES = {12: "invierno", 1: "invierno", 2: "invierno", 3: "primavera", 4: "primavera",
              5: "primavera", 6: "verano", 7: "verano", 8: "verano", 9: "otoño",
              10: "otoño", 11: "otoño"}  # todos los sitios están en el hemisferio norte


def es_entrenamiento(df):
    return df["timestamp"] < C.INICIO_PRUEBA


def limpiar_consumo(df):
    """Marca como nulo (nunca inventa) el consumo que es un fallo evidente de medición.

    * Ceros: un edificio en operación no consume exactamente 0 kWh.
    * Valores idénticos durante 24 h o más: medidor "congelado".
    * Picos extremos (> Q3 + 3·IQR del entrenamiento de ese edificio): solo se anulan
      en ENTRENAMIENTO; en prueba se conservan para no maquillar la evaluación.
    """
    df = df.sort_values(["building_id", "timestamp"]).reset_index(drop=True)
    ent = es_entrenamiento(df)
    y = df["meter_reading"]
    cambio = y.ne(y.shift()) | df["building_id"].ne(df["building_id"].shift())
    largo = y.groupby(cambio.cumsum()).transform("size")
    cero = y.eq(0)
    congelado = (largo >= 24) & y.notna() & ~cero
    cuartiles = df[ent].groupby("building_id")["meter_reading"].quantile([0.25, 0.75]).unstack()
    limite = cuartiles[0.75] + 3 * (cuartiles[0.75] - cuartiles[0.25])
    pico = ent & (y > df["building_id"].map(limite))
    resumen = {"filas": len(df), "nulos_originales": int(y.isna().sum()),
               "ceros": int(cero.sum()), "congelados": int(congelado.sum()),
               "picos_entrenamiento": int(pico.sum())}
    df["consumo"] = y.mask(cero | congelado | pico)
    return df, resumen


def imputar_clima(df):
    """Relleno causal: último valor conocido del mismo sitio y, si falta, mediana de entrenamiento."""
    df = df.copy()
    df["precip_depth_1_hr"] = df["precip_depth_1_hr"].clip(lower=0)  # -1 significa "traza"
    for col in CLIMA:
        df[col + "_faltaba"] = df[col].isna()
        df[col] = df.groupby("building_id")[col].ffill(limit=24)
        ent = es_entrenamiento(df)
        por_edificio = df[ent].groupby("building_id")[col].median()
        df[col] = df[col].fillna(df["building_id"].map(por_edificio))
        df[col] = df[col].fillna(df.loc[ent, col].median())
    return df


def imputar_edificio(df, edificios):
    """year_built y floor_count: mediana del mismo tipo de uso (metadatos), con indicador."""
    df = df.copy()
    for col in ["year_built", "floor_count"]:
        df[col + "_faltaba"] = df[col].isna()
        medianas = edificios.groupby("primary_use")[col].median()
        df[col] = df[col].fillna(df["primary_use"].map(medianas)).fillna(edificios[col].median())
    return df


def crear_variables(df):
    """Variables temporales, históricas y meteorológicas de la hora anterior."""
    df = df.sort_values(["building_id", "timestamp"]).reset_index(drop=True)
    t = df["timestamp"]
    df["hora"] = t.dt.hour
    df["dia_semana"] = t.dt.day_of_week
    df["mes"] = t.dt.month
    df["estacion"] = df["mes"].map(ESTACIONES)
    df["fin_de_semana"] = (df["dia_semana"] >= 5).astype(int)
    for nombre, col, periodo in [("hora", "hora", 24), ("dia", "dia_semana", 7),
                                 ("mes", "mes", 12)]:
        angulo = 2 * np.pi * df[col] / periodo
        df[nombre + "_sen"], df[nombre + "_cos"] = np.sin(angulo), np.cos(angulo)

    # Como cada edificio tiene una rejilla horaria completa, desplazar k filas = k horas.
    g = df.groupby("building_id")["consumo"]
    for k in (1, 2, 24, 168):
        df[f"consumo_h{k}"] = g.shift(k)
    df["media_24h"] = g.transform(lambda s: s.shift(1).rolling(24, min_periods=18).mean())

    gc = df.groupby("building_id")
    temp = gc["air_temperature"].shift(1)
    df["temp_prev"] = temp
    df["grados_calor_prev"] = (temp - 18).clip(lower=0)
    df["grados_frio_prev"] = (18 - temp).clip(lower=0)
    df["rocio_prev"] = gc["dew_temperature"].shift(1)
    df["viento_prev"] = gc["wind_speed"].shift(1)
    df["presion_prev"] = gc["sea_level_pressure"].shift(1)
    df["nubes_prev"] = gc["cloud_coverage"].shift(1)
    df["lluvia_prev"] = gc["precip_depth_1_hr"].shift(1)
    direccion = np.deg2rad(gc["wind_direction"].shift(1))
    df["dir_viento_sen"], df["dir_viento_cos"] = np.sin(direccion), np.cos(direccion)
    df["particion"] = np.where(es_entrenamiento(df), "entrenamiento", "prueba")
    return df


HISTORICAS = ["consumo_h1", "consumo_h2", "consumo_h24", "consumo_h168", "media_24h"]
CALENDARIO = ["hora_sen", "hora_cos", "dia_sen", "dia_cos", "fin_de_semana", "mes_sen", "mes_cos"]
METEO = ["temp_prev", "grados_calor_prev", "grados_frio_prev", "rocio_prev", "viento_prev",
         "presion_prev", "nubes_prev", "lluvia_prev", "dir_viento_sen", "dir_viento_cos"]
EDIFICIO = ["square_feet", "uso_Entertainment/public assembly", "uso_Office",
            "uso_Public services"]  # "Education" es la categoría de referencia


def codificar_uso(df):
    """One-hot de primary_use dejando Education como referencia."""
    df = df.copy()
    for uso in ["Entertainment/public assembly", "Office", "Public services"]:
        df["uso_" + uso] = (df["primary_use"] == uso).astype(int)
    return df


def preparar(muestra, edificios):
    df, resumen = limpiar_consumo(muestra)
    df = imputar_clima(df)
    df = imputar_edificio(df, edificios)
    df = codificar_uso(crear_variables(df))
    necesarias = ["consumo"] + HISTORICAS + METEO
    df["utilizable"] = df[necesarias].notna().all(axis=1)
    resumen["utilizables"] = int(df["utilizable"].sum())
    return df, resumen

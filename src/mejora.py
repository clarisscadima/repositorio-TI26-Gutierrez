"""Versión 2: variables GENERADAS a partir de las columnas originales de ASHRAE.

No se añade ninguna fuente externa ni se inventan datos. Para predecir la hora t solo se usa
información hasta t-1 (el calendario y las características del edificio se conocen de antemano).
Las categorías meteorológicas distinguen "sin dato" para no presentar valores imputados como medidos.
"""
import numpy as np
import pandas as pd

from . import preprocesamiento as P

# Cortes de superficie (pies²): fijos, no dependen del consumo.
CORTES_TAMANO = [0, 30_000, 100_000, np.inf]


def humedad_relativa(temp, rocio):
    """Fórmula de Magnus (constantes de Alduchov y Eskridge, 1996). Devuelve % entre 0 y 100."""
    gamma = lambda t: 17.625 * t / (243.04 + t)
    return (100 * np.exp(gamma(rocio) - gamma(temp))).clip(0, 100)


def _previo(df, columna):
    return df.groupby("building_id")[columna].shift(1)


def _medido_previo(df, columna):
    """Valor de la hora anterior; NaN si en realidad faltaba (antes de imputar)."""
    return df[columna].mask(df[columna + "_faltaba"].astype(bool)).groupby(df["building_id"]).shift(1)


# Combinaciones exactas de otras columnas: no entran en la regresión.
REDUNDANTES = ["cambio_consumo",              # consumo_h1 - consumo_h2
               "depresion_rocio_prev",        # 18 + grados_calor - grados_frio - rocio
               "tipo_dia=fin de semana",      # copia de fin_de_semana
               "tamano_edificio=mediano",     # con 5 edificios, el tamaño queda determinado
               "tamano_edificio=grande"]      # por la superficie y el tipo de uso

NUMERICAS_NUEVAS = ["humedad_prev", "depresion_rocio_prev", "viento_este_prev", "viento_norte_prev",
                    "temp_media_24h", "cambio_temp", "cambio_consumo", "desv_24h", "media_168h"]
CATEGORICAS_NUEVAS = {
    "franja_horaria": ["madrugada", "mañana", "tarde", "noche"],
    "tipo_dia": ["laborable", "fin de semana"],
    "estacion": ["invierno", "primavera", "verano", "otoño"],
    "tamano_edificio": ["pequeño", "mediano", "grande"],
    "confort_prev": ["frío", "templado", "cálido"],
    "cielo_prev": ["despejado", "parcial", "cubierto", "sin dato"],
    "lluvia_prev_cat": ["sin lluvia", "traza o lluvia", "sin dato"],
    "viento_prev_cat": ["norte", "este", "sur", "oeste", "calma", "sin dato"],
}


def crear(df):
    """Añade las variables nuevas a la tabla de la versión 1 (ordenada por edificio y hora)."""
    df = df.sort_values(["building_id", "timestamp"]).reset_index(drop=True)
    g = df.groupby("building_id")

    temp, rocio = _previo(df, "air_temperature"), _previo(df, "dew_temperature")
    df["humedad_prev"] = humedad_relativa(temp, rocio)
    df["depresion_rocio_prev"] = temp - rocio
    velocidad, direccion = _previo(df, "wind_speed"), np.deg2rad(_previo(df, "wind_direction"))
    df["viento_este_prev"] = velocidad * np.sin(direccion)
    df["viento_norte_prev"] = velocidad * np.cos(direccion)
    df["temp_media_24h"] = g["air_temperature"].transform(lambda s: s.shift(1).rolling(24, min_periods=1).mean())
    df["cambio_temp"] = temp - g["air_temperature"].shift(2)
    df["cambio_consumo"] = df["consumo_h1"] - df["consumo_h2"]
    df["desv_24h"] = g["consumo"].transform(lambda s: s.shift(1).rolling(24, min_periods=18).std())
    df["media_168h"] = g["consumo"].transform(lambda s: s.shift(1).rolling(168, min_periods=120).mean())

    df["franja_horaria"] = pd.cut(df["hora"], [-1, 5, 11, 17, 23], labels=CATEGORICAS_NUEVAS["franja_horaria"]).astype(str)
    df["tipo_dia"] = np.where(df["fin_de_semana"] == 1, "fin de semana", "laborable")
    df["tamano_edificio"] = pd.cut(df["square_feet"], CORTES_TAMANO, labels=CATEGORICAS_NUEVAS["tamano_edificio"]).astype(str)
    df["confort_prev"] = np.select([temp < 10, temp <= 22], ["frío", "templado"], "cálido")

    nubes = _medido_previo(df, "cloud_coverage")
    df["cielo_prev"] = np.select([nubes.isna(), nubes <= 2, nubes <= 6], ["sin dato", "despejado", "parcial"], "cubierto")
    lluvia = _medido_previo(df, "precip_depth_1_hr")
    traza = df["precip_depth_1_hr"].gt(0)
    df["lluvia_prev_cat"] = np.select([lluvia.isna(), traza.groupby(df["building_id"]).shift(1) == True],  # noqa: E712
                                      ["sin dato", "traza o lluvia"], "sin lluvia")
    dir_med, vel_med = _medido_previo(df, "wind_direction"), _medido_previo(df, "wind_speed")
    cardinal = ((dir_med.fillna(0) + 45) // 90 % 4).astype(int).map({0: "norte", 1: "este", 2: "sur", 3: "oeste"})
    df["viento_prev_cat"] = np.select([vel_med == 0, dir_med.isna() | vel_med.isna()], ["calma", "sin dato"], cardinal)
    return df.copy()  # compacta la tabla en memoria


def codificar(df, categoricas=CATEGORICAS_NUEVAS):
    """One-hot con categorías fijadas de antemano (la primera es la referencia)."""
    columnas = {}
    for nombre, valores in categoricas.items():
        for v in valores[1:]:
            columnas[f"{nombre}={v}"] = (df[nombre] == v).astype(int)
    return pd.concat([df, pd.DataFrame(columnas, index=df.index)], axis=1), list(columnas)


def interacciones_edificio(df, referencia):
    """Permite que cada edificio tenga su propio peso para la historia y el ciclo diario.

    `referencia` es el edificio base. Para el resto: indicador y producto indicador × variable.
    """
    base = P.HISTORICAS + ["hora_sen", "hora_cos"]
    columnas = {}
    for bid in sorted(df["building_id"].unique()):
        if bid == referencia:
            continue
        marca = (df["building_id"] == bid).astype(float)
        columnas[f"edif{bid}"] = marca
        for v in base:
            columnas[f"edif{bid}:{v}"] = marca * df[v]
    return pd.concat([df, pd.DataFrame(columnas, index=df.index)], axis=1), list(columnas)

"""Carga de los archivos originales, selección de edificios y unión de las tablas."""
import numpy as np
import pandas as pd

from . import config as C


def cargar_edificios():
    return pd.read_csv(C.CRUDOS / "building_metadata.csv")


def cargar_clima():
    return pd.read_csv(C.CRUDOS / "weather_train.csv", parse_dates=["timestamp"])


def cargar_electricidad(tam_bloque=2_000_000):
    """Lee train.csv por bloques y conserva solo el medidor de electricidad (meter == 0).

    Devuelve también un resumen de TODO el archivo (filas, nulos y filas por medidor).
    """
    tipos = {"building_id": "int16", "meter": "int8", "meter_reading": "float32"}
    partes, filas, nulos, por_medidor = [], 0, 0, pd.Series(dtype="int64")
    for bloque in pd.read_csv(C.CRUDOS / "train.csv", dtype=tipos,
                              parse_dates=["timestamp"], chunksize=tam_bloque):
        filas += len(bloque)
        nulos += int(bloque.isna().sum().sum())
        por_medidor = por_medidor.add(bloque["meter"].value_counts(), fill_value=0)
        partes.append(bloque[bloque["meter"] == 0])
    resumen = {"filas": filas, "columnas": 4, "nulos": nulos,
               "por_medidor": {int(k): int(v) for k, v in por_medidor.items()}}
    return pd.concat(partes, ignore_index=True), resumen


def clima_a_hora_local(clima):
    """Convierte las marcas de tiempo del clima de UTC a la hora local de cada sitio.

    En el cambio de horario de otoño una hora local se repite: se promedia.
    """
    partes = []
    for sitio, g in clima.groupby("site_id"):
        local = (g["timestamp"].dt.tz_localize("UTC")
                 .dt.tz_convert(C.ZONAS_HORARIAS[sitio]).dt.tz_localize(None))
        g = g.assign(timestamp=local).groupby(["site_id", "timestamp"], as_index=False).mean()
        partes.append(g)
    return pd.concat(partes, ignore_index=True)


def calidad_por_edificio(electricidad):
    """Completitud y proporción de ceros calculadas SOLO con el periodo de entrenamiento."""
    ent = electricidad[electricidad["timestamp"] < C.INICIO_PRUEBA]
    horas = (pd.Timestamp(C.INICIO_PRUEBA) - pd.Timestamp("2016-01-01")) // pd.Timedelta("1h")
    g = ent.groupby("building_id")["meter_reading"]
    return pd.DataFrame({
        "completitud": g.size() / horas,
        "ceros": ent["meter_reading"].eq(0).groupby(ent["building_id"]).mean(),
        "mediana": g.median(),
    })


def candidatos(electricidad, edificios, clima):
    """Edificios con serie casi completa, pocos ceros, unidades en kWh y clima utilizable."""
    t = calidad_por_edificio(electricidad).join(edificios.set_index("building_id"))
    presion_nula = clima["sea_level_pressure"].isna().groupby(clima["site_id"]).mean()
    sitios_ok = presion_nula[presion_nula < 0.5].index
    return t[(t["completitud"] >= 0.99) & (t["ceros"] < 0.01) & (t["mediana"] > 0)
             & (~t["site_id"].isin(C.SITIOS_KBTU)) & (t["site_id"].isin(sitios_ok))]


def seleccionar_edificios(cand):
    """Elige edificios 'típicos': consumo mediano más cercano a la mediana de su tipo de uso.

    Cada edificio pertenece a un sitio distinto. La regla es determinista.
    """
    elegidos, sitios = [], set()
    for uso in C.USOS_MUESTRA:
        g = cand[cand["primary_use"] == uso]
        distancia = (g["mediana"] - g["mediana"].median()).abs()
        g = g.assign(distancia=distancia)
        g = g[~g["site_id"].isin(sitios) & ~g.index.isin(elegidos)]
        mejor = g.sort_values(["distancia"], kind="stable").index[0]
        elegidos.append(int(mejor))
        sitios.add(int(cand.loc[mejor, "site_id"]))
    return elegidos


def unir(electricidad, edificios, clima_local, ids):
    """Une consumo + edificio (muchos a uno) + clima (muchos a uno).

    Cada edificio se lleva primero a una rejilla horaria completa, para que las horas sin
    lectura queden visibles como nulos. `validate` impide multiplicar filas por error.
    """
    horas = pd.date_range("2016-01-01", "2016-12-31 23:00", freq="h")
    rejilla = pd.MultiIndex.from_product([ids, horas], names=["building_id", "timestamp"])
    base = (electricidad[electricidad["building_id"].isin(ids)]
            .set_index(["building_id", "timestamp"]).reindex(rejilla).reset_index())
    base["meter"] = 0
    base["building_id"] = base["building_id"].astype("int64")
    base["meter_reading"] = base["meter_reading"].astype("float64")
    df = base.merge(edificios, on="building_id", how="left", validate="many_to_one")
    df = df.merge(clima_local, on=["site_id", "timestamp"], how="left", validate="many_to_one")
    assert len(df) == len(rejilla), "La unión cambió el número de filas"
    return df

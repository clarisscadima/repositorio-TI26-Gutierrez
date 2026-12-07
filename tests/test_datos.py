"""Pruebas de uniones, zona horaria y ausencia de fuga de información (con datos sintéticos)."""
import numpy as np
import pandas as pd
import pytest

from src import config as C
from src import datos, preprocesamiento as P


def muestra_sintetica():
    horas = pd.date_range("2016-01-01", "2016-12-31 23:00", freq="h")
    rng = np.random.default_rng(0)
    partes = []
    for bid in (1, 2):
        d = pd.DataFrame({"building_id": bid, "timestamp": horas, "site_id": bid,
                          "meter_reading": rng.uniform(10, 100, len(horas)),
                          "primary_use": "Office", "square_feet": 1000,
                          "year_built": np.nan, "floor_count": np.nan})
        for col in P.CLIMA:
            d[col] = rng.uniform(0, 30, len(horas))
        partes.append(d)
    return pd.concat(partes, ignore_index=True)


EDIFICIOS = pd.DataFrame({"primary_use": ["Office"], "year_built": [2000.0], "floor_count": [3.0]})


def test_union_no_multiplica_filas_y_detecta_duplicados():
    edificios = pd.DataFrame({"building_id": [1], "site_id": [1]})
    consumo = pd.DataFrame({"building_id": [1], "meter": [0],
                            "timestamp": [pd.Timestamp("2016-01-01")], "meter_reading": [5.0]})
    clima = pd.DataFrame({"site_id": [1], "timestamp": [pd.Timestamp("2016-01-01")], "air_temperature": [1.0]})
    assert len(datos.unir(consumo, edificios, clima, [1])) == 8784
    with pytest.raises(pd.errors.MergeError):
        datos.unir(consumo, edificios, pd.concat([clima, clima]), [1])


@pytest.mark.parametrize("sitio,utc,local", [
    (3, "2016-01-15 19:00", "2016-01-15 14:00"),
    (3, "2016-07-15 19:00", "2016-07-15 14:00"),   # sin horario de verano
    (4, "2016-07-15 22:00", "2016-07-15 14:00"),
    (12, "2016-07-15 14:00", "2016-07-15 14:00"),
])
def test_clima_de_utc_a_hora_local(sitio, utc, local):
    clima = pd.DataFrame({"site_id": [sitio], "timestamp": [pd.Timestamp(utc)], "air_temperature": [5.0]})
    assert datos.clima_a_hora_local(clima)["timestamp"].iloc[0] == pd.Timestamp(local)


def test_la_muestra_no_incluye_sitios_con_otra_unidad():
    assert set(C.SITIOS_NO_KWH) == {0, 7}
    muestra = C.PROCESADOS / "muestra.csv"
    if not muestra.exists():
        pytest.skip("requiere los datos: ejecutar el notebook 01")
    sitios = set(pd.read_csv(muestra, usecols=["site_id"])["site_id"])
    assert not sitios & set(C.SITIOS_NO_KWH)


def test_variables_no_usan_el_futuro():
    base = muestra_sintetica()
    corte = pd.Timestamp("2016-06-15 12:00")
    alterada = base.copy()
    futuro = alterada["timestamp"] >= corte
    alterada.loc[futuro, ["meter_reading"] + P.CLIMA] = 999.0
    a, _ = P.preparar(base, EDIFICIOS)
    b, _ = P.preparar(alterada, EDIFICIOS)
    columnas = P.HISTORICAS + P.CALENDARIO + P.METEO
    hasta = a["timestamp"] <= corte  # en la hora del corte aún no se conoce su consumo ni su clima
    pd.testing.assert_frame_equal(a.loc[hasta, columnas], b.loc[hasta, columnas])


def test_la_prueba_no_influye_en_lo_aprendido():
    base = muestra_sintetica()
    alterada = base.copy()
    alterada.loc[alterada["timestamp"] >= C.INICIO_PRUEBA, "meter_reading"] *= 50
    a, _ = P.limpiar_consumo(base)
    b, _ = P.limpiar_consumo(alterada)
    ent = P.es_entrenamiento(a)
    pd.testing.assert_series_equal(a.loc[ent, "consumo"], b.loc[ent, "consumo"])


def test_lags_por_edificio_y_ceros_como_nulos():
    base = muestra_sintetica()
    base.loc[100, "meter_reading"] = 0.0
    df, resumen = P.preparar(base, EDIFICIOS)
    assert resumen["ceros"] == 1
    uno = df[df["building_id"] == 2].reset_index(drop=True)
    assert np.isnan(uno.loc[0, "consumo_h1"])  # no hereda del edificio anterior
    assert uno.loc[25, "consumo_h24"] == uno.loc[1, "consumo"]
    assert np.isnan(df.loc[101, "consumo_h1"])  # el hueco no se salta

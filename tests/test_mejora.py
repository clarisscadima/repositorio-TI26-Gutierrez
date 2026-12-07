"""Pruebas de las variables generadas en la versión 2."""
import numpy as np
import pandas as pd
import pytest

from src import mejora as M
from src import preprocesamiento as P
from tests.test_datos import EDIFICIOS, muestra_sintetica


def preparar(muestra):
    base, _ = P.preparar(muestra, EDIFICIOS)
    return M.crear(base)


def test_humedad_relativa():
    t, r = pd.Series([20.0, 20.0, 30.0]), pd.Series([20.0, 10.0, -10.0])
    h = M.humedad_relativa(t, r)
    assert h.iloc[0] == pytest.approx(100.0)
    assert h.iloc[1] == pytest.approx(52.5, abs=0.5)  # valor de tablas para 20 °C y rocío 10 °C
    assert h.between(0, 100).all()


def test_las_variables_nuevas_no_usan_el_futuro():
    base = muestra_sintetica()
    corte = pd.Timestamp("2016-06-15 12:00")
    alterada = base.copy()
    alterada.loc[alterada["timestamp"] >= corte, ["meter_reading"] + P.CLIMA] = 999.0
    a, b = preparar(base), preparar(alterada)
    columnas = M.NUMERICAS_NUEVAS + list(M.CATEGORICAS_NUEVAS)
    hasta = a["timestamp"] <= corte
    pd.testing.assert_frame_equal(a.loc[hasta, columnas], b.loc[hasta, columnas])


def test_categorias_dentro_del_catalogo_y_sin_dato():
    muestra = muestra_sintetica()
    muestra.loc[10, ["cloud_coverage", "wind_direction"]] = np.nan
    muestra.loc[20, "wind_speed"] = 0.0
    df = preparar(muestra)
    for nombre, valores in M.CATEGORICAS_NUEVAS.items():
        assert set(df[nombre].unique()) <= set(valores), nombre
    assert df.loc[11, "cielo_prev"] == "sin dato"       # faltaba en la hora anterior
    assert df.loc[11, "viento_prev_cat"] == "sin dato"
    assert df.loc[21, "viento_prev_cat"] == "calma"


def test_la_version_1_no_cambia():
    base, _ = P.preparar(muestra_sintetica(), EDIFICIOS)
    nueva = M.crear(base)
    originales = base.sort_values(["building_id", "timestamp"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(nueva[originales.columns].drop(columns="estacion"),
                                  originales.drop(columns="estacion"))
    assert (nueva["estacion"] == originales["estacion"]).all()


def test_interacciones_por_edificio():
    df = preparar(muestra_sintetica())
    nuevo, columnas = M.interacciones_edificio(df, referencia=1)
    assert "edif2" in columnas and "edif1" not in columnas
    assert (nuevo.loc[nuevo["building_id"] == 1, columnas].fillna(0) == 0).all().all()

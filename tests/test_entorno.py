"""Pruebas del entorno simulado y de la actualización de la tabla Q."""
import numpy as np
import pytest

from src.entorno import N_ESTADOS, EntornoEnergia, Parametros
from src.qlearning import actualizar_q, entrenar, evaluar, politica_aleatoria

P = Parametros(suministro=(200.0, 350.0, 550.0), capacidad=900.0,
               umbrales_demanda=(300.0, 450.0), demanda_referencia=400.0)
DEMANDA = np.full(24, 400.0)


def nuevo(**kw):
    env = EntornoEnergia(P)
    env.reset(DEMANDA, DEMANDA, **kw)
    return env


def test_reserva_en_limites_y_disponibilidad_respetada():
    rng = np.random.default_rng(1)
    for semilla in range(200):
        env = EntornoEnergia(P)
        env.reset(rng.uniform(50, 900, 24), rng.uniform(50, 900, 24), semilla=semilla)
        for _ in range(24):
            s, _, _, d = env.step(int(rng.integers(3)))
            assert 0 <= s < N_ESTADOS
            assert 0.0 <= env.reserva <= P.capacidad
            assert d["suministro"] <= d["maximo"]


def test_balance_de_energia():
    rng = np.random.default_rng(2)
    env = nuevo(semilla=3)
    for _ in range(24):
        antes = env.reserva
        _, _, _, d = env.step(int(rng.integers(3)))
        if d["suministro"] >= d["demanda"]:
            assert d["suministro"] == pytest.approx(d["demanda"] + d["carga"] / P.eficiencia + d["desperdicio"])
        else:
            assert d["demanda"] == pytest.approx(d["suministro"] + d["descarga"] + d["insatisfecha"])
        assert env.reserva == pytest.approx(antes + d["carga"] - d["descarga"])


def test_penalizaciones():
    vacia = nuevo(semilla=0, reserva_inicial=0.0)
    _, r_falta, _, d = vacia.step(0)
    assert d["insatisfecha"] == pytest.approx(200.0)
    adecuada = nuevo(semilla=0, reserva_inicial=450.0)
    _, r_ok, _, _ = adecuada.step(1)
    llena = nuevo(semilla=0, reserva_inicial=P.capacidad)
    _, r_exceso, _, d2 = llena.step(2)
    assert d2["desperdicio"] > 0
    assert r_ok > r_exceso > r_falta


def test_recompensa_coincide_con_la_formula_publicada():
    env = nuevo(semilla=11)
    rng = np.random.default_rng(4)
    for hora in range(24):
        _, r, _, d = env.step(int(rng.integers(3)))
        esperada = (1.0 * (d["insatisfecha"] <= 1e-9)
                    - (10 * d["insatisfecha"] + 2 * d["desperdicio"] + d["costo"]) / P.demanda_referencia)
        if hora == 23:
            esperada += 0.9 * (d["reserva"] - P.capacidad / 2) / P.demanda_referencia
        assert r == pytest.approx(esperada)


def test_episodio_termina_en_24_horas():
    env = nuevo()
    finales = [env.step(1)[2] for _ in range(24)]
    assert finales == [False] * 23 + [True]
    with pytest.raises(AssertionError):
        env.step(1)


def test_las_acciones_cambian_el_futuro():
    a, b = nuevo(semilla=5, reserva_inicial=450.0), nuevo(semilla=5, reserva_inicial=450.0)
    for _ in range(3):
        a.step(0)
        b.step(2)
    assert a.reserva < b.reserva
    assert a.observar() != b.observar()


def test_misma_semilla_mismo_escenario():
    assert nuevo(semilla=7).restricciones == nuevo(semilla=7).restricciones


def test_actualizacion_q_normal_y_terminal():
    Q = np.zeros((3, 3))
    Q[1] = [1.0, 4.0, 2.0]
    Q[0, 0] = 2.0
    actualizar_q(Q, 0, 0, r=1.0, s2=1, terminado=False, alfa=0.1, gamma=0.95)
    assert Q[0, 0] == pytest.approx(2.0 + 0.1 * (1.0 + 0.95 * 4.0 - 2.0))
    Q[2, 1] = 2.0
    actualizar_q(Q, 2, 1, r=1.0, s2=1, terminado=True, alfa=0.5, gamma=0.95)
    assert Q[2, 1] == pytest.approx(1.5)


def test_entrenamiento_reproducible_y_mejor_que_azar():
    dias = [(DEMANDA, DEMANDA)]
    env = EntornoEnergia(P)
    q1, _ = entrenar(env, dias, episodios=1500, semilla=42)
    q2, _ = entrenar(env, dias, episodios=1500, semilla=42)
    assert np.array_equal(q1, q2)
    aprendido = evaluar(env, lambda e, s: int(q1[s].argmax()), dias, repeticiones=20)
    azar = evaluar(env, politica_aleatoria(1), dias, repeticiones=20)
    assert aprendido["recompensa"].mean() > azar["recompensa"].mean()
    assert aprendido["violaciones"].sum() == 0

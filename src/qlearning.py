"""Q-Learning tabular implementado a mano, políticas de referencia y evaluación."""
import numpy as np
import pandas as pd

from .entorno import HORAS, N_BLOQUE, N_DISPONIBILIDAD, N_ESTADOS, N_RESERVA


def actualizar_q(Q, s, a, r, s2, terminado, alfa, gamma):
    """Q(s,a) <- Q(s,a) + alfa * [r + gamma * max Q(s',a') - Q(s,a)].

    En un estado terminal no hay futuro: el objetivo es solo r.
    """
    objetivo = r if terminado else r + gamma * Q[s2].max()
    error = objetivo - Q[s, a]
    Q[s, a] += alfa * error
    return error


def tabla_inicial(semilla):
    """Valores diminutos al azar: el agente sin entrenar no prefiere ninguna acción con motivo."""
    return np.random.default_rng(semilla).uniform(-0.01, 0.01, size=(N_ESTADOS, 3))


def entrenar(entorno, dias, episodios=10_000, alfa=0.1, gamma=0.95, eps_inicial=1.0,
             eps_minimo=0.05, semilla=42, puntos_control=()):
    """`dias` es una lista de (demanda[24], pronostico[24]). Estrategia epsilon-greedy."""
    rng = np.random.default_rng(semilla)
    Q = tabla_inicial(semilla)
    # decaimiento exponencial que alcanza el mínimo al 80 % del entrenamiento
    decaimiento = (eps_minimo / eps_inicial) ** (1 / (0.8 * episodios))
    eps = eps_inicial
    recompensas, epsilons, copias = np.zeros(episodios), np.zeros(episodios), {}
    if 0 in puntos_control:
        copias[0] = Q.copy()
    for ep in range(episodios):
        demanda, pronostico = dias[rng.integers(len(dias))]
        s = entorno.reset(demanda, pronostico, semilla=int(rng.integers(2**31)))
        terminado, total = False, 0.0
        while not terminado:
            a = int(rng.integers(3)) if rng.random() < eps else int(Q[s].argmax())
            s2, r, terminado, _ = entorno.step(a)
            actualizar_q(Q, s, a, r, s2, terminado, alfa, gamma)
            s, total = s2, total + r
        recompensas[ep], epsilons[ep] = total, eps
        eps = max(eps_minimo, eps * decaimiento)
        if ep + 1 in puntos_control:
            copias[ep + 1] = Q.copy()
    return Q, {"recompensas": recompensas, "epsilons": epsilons, "copias": copias}


# ---- Políticas: función (entorno, estado) -> acción -------------------------------
def politica_q(Q):
    return lambda env, s: int(Q[s].argmax())


def politica_aleatoria(semilla=0):
    rng = np.random.default_rng(semilla)
    return lambda env, s: int(rng.integers(3))


def politica_fija(accion):
    return lambda env, s: accion


def politica_pronostico(env, s):
    """Heurística 1: suministrar según el pronóstico y corregir si la reserva está en un extremo."""
    nivel_demanda, nivel_reserva, _, _ = env.componentes_estado()
    if nivel_reserva <= 1:
        return min(nivel_demanda + 1, 2)
    if nivel_reserva == N_RESERVA - 1:
        return max(nivel_demanda - 1, 0)
    return nivel_demanda


def politica_tarifa(env, s):
    """Heurística 2: además, cargar en horas valle y usar la batería en horas punta."""
    nivel_demanda, nivel_reserva, bloque, _ = env.componentes_estado()
    if bloque <= 1:
        return 2 if nivel_reserva < N_RESERVA - 1 else 1
    if bloque == N_BLOQUE - 2 and nivel_reserva >= 2:
        return max(nivel_demanda - 1, 0)
    return politica_pronostico(env, s)


# ---- Evaluación -------------------------------------------------------------------
def jugar_dia(entorno, politica, demanda, pronostico, semilla, reserva_inicial):
    s = entorno.reset(demanda, pronostico, semilla=semilla, reserva_inicial=reserva_inicial)
    filas, terminado = [], False
    for hora in range(HORAS):
        a = politica(entorno, s)
        s, r, terminado, det = entorno.step(a)
        filas.append({"hora": hora, "accion": a, "recompensa": r, **det})
    assert terminado
    return pd.DataFrame(filas)


def evaluar(entorno, politica, dias, repeticiones=5):
    """Mismos días y mismas semillas para todas las políticas; reserva inicial al 50 %."""
    resultados = []
    for rep in range(repeticiones):
        for i, (demanda, pronostico) in enumerate(dias):
            t = jugar_dia(entorno, politica, demanda, pronostico, semilla=1000 * rep + i,
                          reserva_inicial=entorno.p.capacidad / 2)
            resultados.append({
                "recompensa": t["recompensa"].sum(),
                "demanda_satisfecha_pct": 100 * (1 - t["insatisfecha"].sum() / t["demanda"].sum()),
                "insatisfecha_kwh": t["insatisfecha"].sum(),
                "desperdicio_kwh": t["desperdicio"].sum(),
                "costo": t["costo"].sum(),
                "reserva_final_pct": 100 * t["reserva"].iloc[-1] / entorno.p.capacidad,
                **{k: t[k].sum() for k in ("r_cobertura", "r_deficit", "r_desperdicio",
                                           "r_costo", "r_reserva")},
                "violaciones": int(((t["suministro"] > t["maximo"] + 1e-9) | (t["reserva"] < -1e-9)
                                    | (t["reserva"] > entorno.p.capacidad + 1e-9)).sum()),
            })
    return pd.DataFrame(resultados)

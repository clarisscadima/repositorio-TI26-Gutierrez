"""Demostración en consola del agente, hora a hora, antes y después de entrenar.

Uso (desde la carpeta del proyecto, tras ejecutar los notebooks 01-05):
    python -m src.demo                 # día laborable representativo de prueba
    python -m src.demo --fecha 2016-11-15 --pausa 0.6
No vuelve a entrenar ni a descargar datos: usa models/tabla_q.npy y data/processed/predicciones.csv.
"""
import argparse
import time

import numpy as np
import pandas as pd

from . import config as C
from . import qlearning as Q_
from . import utilidades as U
from .entorno import ACCIONES, EntornoEnergia, Parametros


def cargar():
    m = U.leer_metricas("q_learning")
    par = {k: tuple(v) if isinstance(v, list) else v for k, v in m["parametros"].items()}
    p = pd.read_csv(C.PROCESADOS / "predicciones.csv", parse_dates=["timestamp"])
    h = p.groupby("timestamp").agg(d=("consumo", "sum"), f=("prediccion", "sum"), n=("consumo", "size"))
    dias = {str(f): (g["d"].to_numpy(), g["f"].to_numpy())
            for f, g in h.groupby(h.index.date) if len(g) == 24 and (g["n"] == 5).all()}
    return EntornoEnergia(Parametros(**par)), dias, np.load(C.MODELOS / "tabla_q.npy")


def fecha_representativa(dias):
    laborables = sorted((d.sum(), f) for f, (d, _) in dias.items()
                        if f >= C.INICIO_PRUEBA and pd.Timestamp(f).day_of_week < 5)
    return laborables[len(laborables) // 2][1]


def jugar(env, Q, dia, semilla, titulo, pausa):
    s = env.reset(*dia, semilla=semilla, reserva_inicial=env.p.capacidad / 2)
    print(f"\n=== {titulo} ===")
    print("hora estado (dem,res,bloq,restr) acción  demanda sumin. reserva déficit desperd. recompensa")
    total = 0.0
    for hora in range(24):
        comp = env.componentes_estado()
        a = int(Q[s].argmax())
        s, r, _, d = env.step(a)
        total += r
        print(f"{hora:>4} {str(comp):<26} {ACCIONES[a]:<6} {d['demanda']:7.0f} {d['suministro']:6.0f} "
              f"{d['reserva']:7.0f} {d['insatisfecha']:7.0f} {d['desperdicio']:8.0f} {r:10.2f}")
        time.sleep(pausa)
    print(f"Recompensa acumulada del día: {total:.2f}")
    return total


def un_paso_de_aprendizaje(env, dia, semilla):
    s = env.reset(*dia, semilla=semilla, reserva_inicial=env.p.capacidad / 2)
    Q = Q_.tabla_inicial(C.SEMILLA)
    s2, r, fin, _ = env.step(1)
    antes, mejor_siguiente = Q[s, 1], Q[s2].max()
    Q_.actualizar_q(Q, s, 1, r, s2, fin, alfa=0.1, gamma=0.95)
    print(f"\nUn paso de aprendizaje: Q(s={s}, media) = {antes:.4f} + 0.1*({r:.3f} + 0.95*{mejor_siguiente:.4f}"
          f" - ({antes:.4f})) = {Q[s, 1]:.4f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fecha", help="AAAA-MM-DD (día completo)")
    ap.add_argument("--pausa", type=float, default=0.0, help="segundos entre horas")
    args = ap.parse_args()
    env, dias, Q = cargar()
    fecha = args.fecha or fecha_representativa(dias)
    if fecha not in dias:
        raise SystemExit(f"No hay datos completos para {fecha}")
    # Misma semilla que el notebook 05: posición del día dentro de la prueba
    semilla = sorted(f for f in dias if f >= C.INICIO_PRUEBA).index(fecha) if fecha >= C.INICIO_PRUEBA else 0
    print(f"Fecha: {fecha} (demanda real; batería, tarifas y restricciones simuladas)")
    antes = jugar(env, Q_.tabla_inicial(C.SEMILLA), dias[fecha], semilla, "ANTES de entrenar", args.pausa)
    despues = jugar(env, Q, dias[fecha], semilla, "DESPUÉS de entrenar", args.pausa)
    un_paso_de_aprendizaje(env, dias[fecha], semilla)
    print(f"\nResumen: antes {antes:.2f} · después {despues:.2f}")


if __name__ == "__main__":
    main()

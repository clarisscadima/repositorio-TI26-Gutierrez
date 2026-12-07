"""Entorno SIMULADO de distribución de electricidad con batería de reserva.

Datos reales: la demanda horaria (suma de los 5 edificios) y su pronóstico (regresión lineal).
Parámetros simulados: niveles de suministro, batería, tarifas, restricciones y recompensas.

En cada hora el agente observa el estado, elige cuánta energía pedir al suministro y el entorno:
  - si sobra energía, carga la batería (con pérdidas) y desperdicia lo que no cabe;
  - si falta, descarga la batería y lo que no se cubre queda como demanda insatisfecha.
"""
from dataclasses import dataclass

import numpy as np

HORAS = 24
ACCIONES = ["baja", "media", "alta"]
N_DEMANDA, N_RESERVA, N_BLOQUE, N_DISPONIBILIDAD = 3, 5, 6, 2
N_ESTADOS = N_DEMANDA * N_RESERVA * N_BLOQUE * N_DISPONIBILIDAD


@dataclass(frozen=True)
class Parametros:
    suministro: tuple            # kWh de las acciones baja, media y alta
    capacidad: float             # kWh que caben en la batería
    umbrales_demanda: tuple      # cortes del pronóstico para demanda baja/media/alta
    demanda_referencia: float    # kWh; normaliza la recompensa
    eficiencia: float = 0.90     # fracción de la energía sobrante que llega a la batería
    # precio relativo por bloque de 4 h: 0-4, 4-8 (valle), 8-12, 12-16, 16-20 (punta), 20-24
    precios: tuple = (0.5, 0.5, 1.0, 1.0, 2.0, 1.0)
    prob_restriccion: float = 0.08   # de disponible a restringido
    prob_recuperacion: float = 0.40  # de restringido a disponible
    premio_cobertura: float = 1.0
    castigo_insatisfecha: float = 10.0
    castigo_desperdicio: float = 2.0
    peso_costo: float = 1.0
    valor_reserva: float = 0.9       # al final del día, por kWh sobre/bajo media batería


class EntornoEnergia:
    def __init__(self, parametros: Parametros):
        self.p = parametros

    # ---- Episodio -----------------------------------------------------------------
    def reset(self, demanda, pronostico, semilla=0, reserva_inicial=None):
        """Inicia una jornada de 24 h. `semilla` fija reserva inicial y restricciones."""
        assert len(demanda) == HORAS and len(pronostico) == HORAS
        rng = np.random.default_rng(semilla)
        self.demanda = np.asarray(demanda, dtype=float)
        self.pronostico = np.asarray(pronostico, dtype=float)
        fraccion = rng.uniform(0.2, 0.8)
        self.reserva = fraccion * self.p.capacidad if reserva_inicial is None else float(reserva_inicial)
        # La disponibilidad se genera al empezar para que todas las estrategias vean lo mismo.
        azar = rng.random(HORAS)
        restringido, self.restricciones = False, []
        for u in azar:
            restringido = (u >= self.p.prob_recuperacion) if restringido else (u < self.p.prob_restriccion)
            self.restricciones.append(int(restringido))
        self.t = 0
        return self.observar()

    def componentes_estado(self):
        """Lo que el agente puede ver ANTES de decidir (nunca la demanda real de la hora)."""
        t = min(self.t, HORAS - 1)
        nivel_demanda = int(np.searchsorted(self.p.umbrales_demanda, self.pronostico[t]))
        nivel_reserva = min(int(self.reserva / self.p.capacidad * N_RESERVA), N_RESERVA - 1)
        return nivel_demanda, nivel_reserva, t // 4, self.restricciones[t]

    def observar(self):
        d, r, b, x = self.componentes_estado()
        return ((d * N_RESERVA + r) * N_BLOQUE + b) * N_DISPONIBILIDAD + x

    def step(self, accion):
        """Aplica la acción. Devuelve (estado siguiente, recompensa, terminado, detalle)."""
        assert self.t < HORAS, "El episodio ya terminó"
        p = self.p
        bloque, restringido = self.t // 4, self.restricciones[self.t]
        maximo = p.suministro[1] if restringido else p.suministro[2]
        suministro = min(p.suministro[accion], maximo)
        demanda = self.demanda[self.t]
        desperdicio = insatisfecha = descarga = carga = 0.0
        balance = suministro - demanda
        if balance >= 0:
            carga = min(balance * p.eficiencia, p.capacidad - self.reserva)
            desperdicio = balance - carga / p.eficiencia
        else:
            descarga = min(-balance, self.reserva)
            insatisfecha = -balance - descarga
        self.reserva = float(np.clip(self.reserva + carga - descarga, 0.0, p.capacidad))
        costo = p.precios[bloque] * suministro
        cobertura = p.premio_cobertura * (insatisfecha <= 1e-9)
        r_deficit = -p.castigo_insatisfecha * insatisfecha / p.demanda_referencia
        r_desperdicio = -p.castigo_desperdicio * desperdicio / p.demanda_referencia
        r_costo = -p.peso_costo * costo / p.demanda_referencia
        recompensa = cobertura + r_deficit + r_desperdicio + r_costo
        r_reserva = 0.0
        self.t += 1
        terminado = self.t >= HORAS
        if terminado:
            r_reserva = p.valor_reserva * (self.reserva - p.capacidad / 2) / p.demanda_referencia
            recompensa += r_reserva
        detalle = {"demanda": demanda, "suministro": suministro, "carga": carga,
                   "descarga": descarga, "desperdicio": desperdicio, "insatisfecha": insatisfecha,
                   "costo": costo, "reserva": self.reserva, "restringido": restringido,
                   "maximo": maximo, "r_cobertura": float(cobertura), "r_deficit": r_deficit,
                   "r_desperdicio": r_desperdicio, "r_costo": r_costo, "r_reserva": r_reserva}
        return self.observar(), float(recompensa), terminado, detalle

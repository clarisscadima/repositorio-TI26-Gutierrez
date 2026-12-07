"""Genera docs/presentacion.pptx (16:9) con las métricas y figuras reales.

    python docs/generar_presentacion.py
    powershell -File docs/exportar_pdf.ps1
"""
import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

RAIZ = Path(__file__).resolve().parents[1]
FIG = RAIZ / "results" / "figures"
M = {n: json.loads((RAIZ / "results" / "metrics" / f"{n}.json").read_text(encoding="utf-8"))
     for n in ["eda", "preprocesamiento", "regresion", "kmeans", "q_learning"]}
REG, KM, RL = M["regresion"], M["kmeans"], M["q_learning"]


def n(x, d=2):
    return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


AZUL, ACENTO = RGBColor(0x0B, 0x3C, 0x5D), RGBColor(0xE6, 0x9F, 0x00)
GRIS, CLARO = RGBColor(0x33, 0x3F, 0x48), RGBColor(0xF1, 0xF5, 0xF8)
BLANCO = RGBColor(255, 255, 255)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)


def caja(s, x, y, w, h, relleno=None, forma=MSO_SHAPE.RECTANGLE):
    f = s.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    f.line.fill.background()
    f.shadow.inherit = False
    f.fill.solid()
    f.fill.fore_color.rgb = relleno or CLARO
    return f


def texto(s, x, y, w, h, lineas, tam=18, color=GRIS, negrita=False, centro=False, vi=MSO_ANCHOR.TOP):
    t = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    t.word_wrap, t.vertical_anchor = True, vi
    for i, linea in enumerate([lineas] if isinstance(lineas, str) else lineas):
        p = t.paragraphs[0] if i == 0 else t.add_paragraph()
        p.space_after = Pt(8)
        p.alignment = PP_ALIGN.CENTER if centro else PP_ALIGN.LEFT
        for j, trozo in enumerate(linea.split("**")):
            r = p.add_run()
            r.text = trozo
            r.font.size, r.font.color.rgb, r.font.name = Pt(tam), color, "Calibri"
            r.font.bold = negrita or j % 2 == 1


def diapositiva(titulo, mensaje=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    caja(s, 0, 0, 13.333, 0.12, AZUL)
    texto(s, 0.55, 0.3, 12.2, 0.7, titulo, 30, AZUL, True)
    caja(s, 0.65, 1.02, 1.1, 0.07, ACENTO)
    if mensaje:
        texto(s, 0.55, 1.2, 12.2, 0.5, mensaje, 17)
    texto(s, 12.3, 7.02, 0.8, 0.35, str(len(prs.slides)), 11, centro=True)
    return s


def imagen(s, archivo, x, y, w, h):
    """Inserta la figura ajustada y centrada dentro del marco (x, y, w, h)."""
    ruta = str(FIG / f"{archivo}.png") if isinstance(archivo, str) else archivo
    ancho, alto = Image.open(ruta).size
    if not isinstance(ruta, str):
        ruta.seek(0)
    escala = min(w / ancho, h / alto)
    aw, ah = ancho * escala, alto * escala
    s.shapes.add_picture(ruta, Inches(x + (w - aw) / 2), Inches(y + (h - ah) / 2), Inches(aw), Inches(ah))


def formula(s, tex, x, y, w, h):
    fig = plt.figure(figsize=(0.1, 0.1))
    fig.text(0, 0, f"${tex}$", fontsize=20, color="#0B3C5D")
    b = io.BytesIO()
    fig.savefig(b, dpi=300, bbox_inches="tight", pad_inches=0.05, transparent=True)
    plt.close(fig)
    b.seek(0)
    imagen(s, b, x, y, w, h)


def tarjetas(s, items, y, h, x0=0.6, ancho_total=12.1, tam=16, tam_titulo=19):
    w = (ancho_total - 0.25 * (len(items) - 1)) / len(items)
    for i, (titulo, cuerpo) in enumerate(items):
        x = x0 + i * (w + 0.25)
        caja(s, x, y, w, h)
        caja(s, x, y, w, 0.09, ACENTO)
        texto(s, x + 0.15, y + 0.22, w - 0.3, 0.5, titulo, tam_titulo, AZUL, True)
        texto(s, x + 0.15, y + 0.8, w - 0.3, h - 0.9, cuerpo, tam)


def tabla(s, datos, x, y, w, anchos=None, tam=14, alto_fila=0.4):
    t = s.shapes.add_table(len(datos), len(datos[0]), Inches(x), Inches(y), Inches(w),
                           Inches(alto_fila * len(datos))).table
    for j, a in enumerate(anchos or []):
        t.columns[j].width = Inches(a)
    for i, fila in enumerate(datos):
        for j, v in enumerate(fila):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = AZUL if i == 0 else (CLARO if i % 2 else BLANCO)
            c.text = str(v) or " "
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            r = c.text_frame.paragraphs[0].runs[0]
            r.font.size, r.font.name = Pt(tam), "Calibri"
            r.font.color.rgb = BLANCO if i == 0 else GRIS
            r.font.bold = i == 0


def cifras(s, items, y, x0=0.6, ancho_total=12.1, h=1.35):
    w = (ancho_total - 0.25 * (len(items) - 1)) / len(items)
    for i, (valor, etiqueta) in enumerate(items):
        x = x0 + i * (w + 0.25)
        caja(s, x, y, w, h)
        texto(s, x, y + 0.08, w, 0.7, valor, 32, AZUL, True, True)
        texto(s, x + 0.05, y + 0.8, w - 0.1, h - 0.8, etiqueta, 13, centro=True)


# 1. Portada
s = prs.slides.add_slide(prs.slide_layouts[6])
caja(s, 0, 0, 13.333, 7.5, AZUL)
caja(s, 0.9, 3.95, 2.2, 0.09, ACENTO)
texto(s, 0.85, 0.7, 11, 0.5, "UNIVERSIDAD DEL VALLE · Ingeniería en Sistemas Informáticos", 18, BLANCO)
texto(s, 0.85, 1.9, 11.5, 1.9, "Predicción de demanda de electricidad", 48, BLANCO, True)
texto(s, 0.85, 4.25, 11.5, 0.5, "Escenario N.º 6 · Regresión lineal, K-Means y Q-Learning", 22, BLANCO)
texto(s, 0.85, 5.5, 11.5, 1.2, ["Bricely Clariss Gutierrez Cadima", "Diciembre de 2026"], 18, BLANCO)

# 2. Problema
s = diapositiva("El problema", "¿Cuánta electricidad poner a disposición de los edificios, hora a hora?")
tarjetas(s, [("Si entrego de menos", "Parte de la demanda queda sin atender. Es el error más grave."),
             ("Si entrego de más", "La energía se desperdicia y sube el costo de operación."),
             ("La demanda cambia", "Hora, día, época del año, clima y tipo de edificio."),
             ("Las decisiones pesan", "Con una batería, lo que hago ahora limita lo que podré hacer después.")], 2.2, 3.3)

# 3. Objetivos
s = diapositiva("Objetivos")
caja(s, 0.6, 1.5, 12.1, 1.2)
texto(s, 0.85, 1.55, 11.7, 1.1, "**General:** estimar la demanda eléctrica, describir sus patrones y aprender a distribuir energía en un entorno simulado.", 20, vi=MSO_ANCHOR.MIDDLE)
tarjetas(s, [("1. Predecir", "Consumo de la hora siguiente con regresión lineal."),
             ("2. Descubrir", "Niveles de demanda baja, media y alta con K-Means."),
             ("3. Decidir", "Estrategia de suministro aprendida con Q-Learning."),
             ("Siempre", "Datos reales, sin fuga de información y reproducible.")], 3.1, 2.8)

# 4. Solución
s = diapositiva("Solución propuesta", "Tres algoritmos que se complementan")
pasos = [("Datos reales", "ASHRAE 2016"), ("Regresión lineal", "¿Cuánto se consumirá?"),
         ("K-Means", "¿Qué nivel de demanda es?"), ("Q-Learning", "¿Cuánto suministro?")]
for i, (a, b) in enumerate(pasos):
    x = 0.6 + i * 3.15
    caja(s, x, 2.7, 2.65, 1.7, AZUL if i else GRIS, MSO_SHAPE.ROUNDED_RECTANGLE)
    texto(s, x, 2.85, 2.65, 0.6, a, 20, BLANCO, True, True)
    texto(s, x + 0.1, 3.55, 2.45, 0.7, b, 15, BLANCO, centro=True)
    if i < 3:
        caja(s, x + 2.7, 3.35, 0.4, 0.4, ACENTO, MSO_SHAPE.RIGHT_ARROW)
texto(s, 0.6, 5.1, 12.1, 1, "El agente de Q-Learning observa el **pronóstico** de la regresión (nunca la demanda real) y usa umbrales obtenidos con un K-Means aparte sobre ese pronóstico.", 18, centro=True)

# 5. Dataset
s = diapositiva("Dataset: ASHRAE – Great Energy Predictor III", "Fuente: Kaggle · consumo horario, clima y edificios (2016)")
cifras(s, [(n(M["eda"]["filas_train"] / 1e6, 1) + " M", "lecturas originales"), ("1.449", "edificios"),
           (n(M["eda"]["filas_muestra"], 0), "registros en la muestra"), ("16", "columnas: 11 numéricas, 4 categóricas")], 1.85)
tabla(s, [["Edificio", "Sitio", "Uso", "Superficie (pies²)"]] +
      [[e["building_id"], e["site_id"], e["primary_use"], n(e["square_feet"], 0)] for e in M["eda"]["tabla_edificios"]],
      0.6, 3.55, 12.1, [2, 1.5, 5.6, 3])
texto(s, 0.6, 6.2, 12.1, 0.7, "Solo electricidad. Un edificio por sitio, con serie casi completa. En la muestra varían 9 de las 11 numéricas (año y pisos casi sin dato).", 15)

# 6. Variables
s = diapositiva("Variables utilizadas", "X = lo que se sabe antes de la hora · Y = consumo de la hora (kWh)")
tarjetas(s, [("Historia", ["Consumo 1, 2, 24 y 168 h antes", "Promedio de las 24 h previas"]),
             ("Calendario", ["Hora, día y mes en forma cíclica", "Fin de semana"]),
             ("Clima (hora previa)", ["Grados de calor y frío", "Rocío, viento, presión, nubes, lluvia"]),
             ("Edificio", ["Superficie", "Tipo de uso (one-hot)"])], 2.1, 3.0, tam=17)
texto(s, 0.6, 5.6, 12.1, 0.8, "25 variables predictoras. site_id y building_id no entran: repiten la información del edificio.", 17, centro=True)

# 7. EDA
s = diapositiva("Análisis exploratorio", "Cada edificio tiene su propio ritmo diario y semanal")
imagen(s, "eda_05_hora_dia", 0.5, 1.8, 12.3, 3.9)
texto(s, 0.6, 5.9, 12.1, 1, ["Laborables ≈ 1,17 veces la mediana; fin de semana ≈ 0,99. El edificio de entretenimiento (1316) tiene su máximo por la tarde-noche.", "La demanda alta aparece en el 23,2 % de las horas laborables (9–17 h) y en el 3,7 % del fin de semana."], 17)

# 9. Preprocesamiento
s = diapositiva("Preprocesamiento", "Regla de oro: para la hora t solo se usa lo conocido hasta t−1")
tabla(s, [["Problema", "Qué se hizo"],
          ["Clima desfasado respecto al consumo", "Desfase fijo por sitio, verificado con BDG2"],
          ["Sitios en kBTU y MJ (0 y 7)", "Verificado: los 5 edificios elegidos están en kWh"],
          [f"{M['preprocesamiento']['ceros']} ceros y {M['preprocesamiento']['congelados']} horas congeladas", "Marcados como nulos (no se inventa consumo)"],
          ["Nulos del clima (nubes 49 %)", "Último valor conocido o mediana de entrenamiento"],
          ["Texto y escalas distintas", "One-hot y estandarización (solo con entrenamiento)"]], 0.6, 1.9, 12.1, [5.2, 6.9], 16, 0.55)
texto(s, 0.6, 5.7, 12.1, 0.9, f"Partición cronológica: **{n(M['preprocesamiento']['entrenamiento'], 0)}** filas de entrenamiento (ene → 18-oct) y **{n(M['preprocesamiento']['prueba'], 0)}** de prueba (19-oct → dic).", 18, centro=True)

# 10. Regresión: fundamentos
s = diapositiva("Regresión lineal: fundamentos", "Supervisado: aprende de ejemplos con la respuesta correcta")
formula(s, r"\hat{y}=\beta_0+\beta_1x_1+\beta_2x_2+\cdots+\beta_nx_n", 1.5, 1.95, 10.3, 0.8)
formula(s, r"J(\beta)=\frac{1}{m}\sum_{i=1}^{m}(y_i-\hat{y}_i)^2\qquad \hat{\beta}=(X^TX)^{-1}X^Ty", 1.5, 3.0, 10.3, 1.2)
tarjetas(s, [("Intercepto β₀", "Predicción base, con las variables en su promedio."),
             ("Coeficientes βⱼ", "Cuánto cambia la predicción al subir una variable, con las demás fijas."),
             ("Pérdida", "Error cuadrático medio: castiga más los errores grandes.")], 4.7, 1.9)

# 11. Regresión: resultados
s = diapositiva("Regresión lineal: resultados en prueba", "Comparada con modelos base sobre las mismas filas")
tabla(s, [["Modelo", "MAE (kWh)", "RMSE (kWh)", "R²"]] + [[k, n(v["MAE"]), n(v["RMSE"]), n(v["R2"], 3)] for k, v in REG["prueba"].items()],
      0.6, 1.85, 6.4, [3.1, 1.15, 1.25, 0.9], 14, 0.5)
imagen(s, "sup_02_semana", 7.2, 1.8, 5.6, 2.8)
cifras(s, [(n(REG["mejora_mae_vs_persistencia"] * 100, 1) + " %", "menos MAE que repetir la hora anterior")], 4.6, 0.6, 3.0, 1.55)
caja(s, 3.9, 4.6, 8.8, 1.55)
texto(s, 4.1, 4.65, 8.5, 1.45, ["**La persistencia gana en 3 de los 5 edificios** (321, 746 y 1316).", "En validación, un modelo por edificio la habría superado en los 5: el modelo único es la causa."], 17, vi=MSO_ANCHOR.MIDDLE)
texto(s, 0.6, 6.35, 12.1, 0.6, f"Mejora real pero pequeña: IC 95 % de {n(REG['intervalo']['global'][1])} a {n(REG['intervalo']['global'][2])} kWh. Sin sobreajuste: MAE 5,46 en entrenamiento y {n(REG['prueba']['Regresión lineal']['MAE'])} en prueba.", 15, centro=True)

# 12. K-Means: fundamentos
s = diapositiva("K-Means: fundamentos", "No supervisado: agrupa horas parecidas sin etiquetas")
formula(s, r"J=\sum_{k=1}^{K}\sum_{x_i\in C_k}\Vert x_i-\mu_k\Vert^2", 2.5, 1.85, 8.3, 1.2)
tarjetas(s, [("1. Asignar", "Cada hora va al centroide más cercano (distancia euclidiana)."),
             ("2. Actualizar", "Cada centroide pasa a ser el promedio de sus puntos."),
             ("3. Repetir", "Hasta que los centroides dejan de moverse.")], 3.25, 1.85)
texto(s, 0.6, 5.5, 12.1, 1.2, ["**Variables:** carga (posición entre el mínimo y máximo habitual de cada edificio) y cambio frente a las 24 h previas.", "Se estandarizan para que ambas pesen igual."], 17, centro=True)

# 13. K-Means: elección de K
s = diapositiva("K-Means: ¿cuántos grupos?", "Codo, silueta y estabilidad para K de 2 a 10")
imagen(s, "nosup_01_codo_silueta", 0.5, 1.75, 12.3, 3.8)
caja(s, 0.6, 5.75, 12.1, 1.05)
texto(s, 0.85, 5.8, 11.7, 0.95, "La silueta favorece **K=2 (0,54)**. Se usa **K=3 (0,42)** porque el escenario pide tres niveles, es estable (ARI 0,97) y se interpreta bien.", 18, vi=MSO_ANCHOR.MIDDLE)

# 14. K-Means: resultados
s = diapositiva("K-Means: tres niveles de demanda", "Etiquetas puestas después, mirando los centroides")
imagen(s, "nosup_02_grupos", 0.5, 1.75, 6.6, 5.0)
tabla(s, [["Grupo", "Carga", "Cambio", "% del año"]] +
      [[g, n(KM["centroides"][g]["carga"]), n(KM["centroides"][g]["cambio"]), n(100 * KM["tamanos"][g] / sum(KM["tamanos"].values()), 1)] for g in ("baja", "media", "alta")],
      7.4, 1.95, 5.3, [1.7, 1.1, 1.2, 1.3], 15, 0.48)
texto(s, 7.4, 4.2, 5.3, 2.6, ["**Baja:** noches y muchos fines de semana.", "**Media:** parecido al promedio del día.", "**Alta:** horas de actividad en laborables.", "Separación moderada: la demanda es un continuo."], 17)

# 15. Refuerzo: idea
s = diapositiva("Aprendizaje por refuerzo", "Como un niño: termina la tarea → ve televisión → aprende qué le conviene")
for i, (a, b) in enumerate([("Observa", "el estado"), ("Decide", "una acción"), ("El entorno", "responde"), ("Recibe", "recompensa"), ("Aprende", "actualiza Q")]):
    x = 0.6 + i * 2.5
    caja(s, x, 2.5, 2.0, 2.0, AZUL, MSO_SHAPE.OVAL)
    texto(s, x, 2.5, 2.0, 2.0, [a, b], 18, BLANCO, True, True, MSO_ANCHOR.MIDDLE)
    if i < 4:
        caja(s, x + 2.06, 3.3, 0.38, 0.4, ACENTO, MSO_SHAPE.RIGHT_ARROW)
texto(s, 0.6, 5.1, 12.1, 1.2, "**Agente:** quien distribuye energía. **Entorno:** simulación con demanda real, batería, tarifa y restricciones. **Episodio:** un día de 24 horas.", 18, centro=True)

# 16. Entorno
p = RL["parametros"]
s = diapositiva("Diseño del entorno", "Qué es real y qué es simulado")
tarjetas(s, [("Real (dataset)", ["Demanda horaria: suma de los 5 edificios", "Pronóstico: regresión lineal", f"{RL['dias']['entrenamiento']} días para entrenar y {RL['dias']['prueba']} para evaluar"]),
             ("Simulado", [f"Suministro: {n(p['suministro'][0], 0)} / {n(p['suministro'][1], 0)} / {n(p['suministro'][2], 0)} kWh", f"Batería de {n(p['capacidad'], 0)} kWh (eficiencia 90 %)", "Tarifa punta de 16 a 20 h (×2)", "Restricciones aleatorias de suministro"])], 1.9, 3.3, tam=18)
texto(s, 0.6, 5.55, 12.1, 1.2, ["Sobra energía → carga la batería; lo que no cabe se **desperdicia**.", "Falta energía → descarga la batería; lo que no se cubre queda **insatisfecho**."], 18, centro=True)

# 17. Estados, acciones, recompensas
s = diapositiva("Estados, acciones y recompensas")
tabla(s, [["Estado (180 combinaciones)", "Niveles"], ["Demanda pronosticada", "3"], ["Reserva de la batería", "5"], ["Bloque horario / tarifa", "6"], ["Disponibilidad", "2"]], 0.6, 1.5, 6.2, [4.8, 1.4], 16, 0.45)
tarjetas(s, [("3 acciones", ["Suministrar cantidad **baja**, **media** o **alta**."])], 1.5, 2.25, 7.1, 5.6, 18)
formula(s, r"r=1[\mathrm{sin\ deficit}]-\frac{10\,\mathrm{deficit}+2\,\mathrm{desperdicio}+\mathrm{tarifa}\cdot\mathrm{suministro}}{D_{ref}}", 0.7, 4.3, 11.9, 1.2)
texto(s, 0.6, 5.8, 12.1, 0.9, "Al final del día se premia o castiga la reserva que queda: vaciar la batería no es gratis.", 18, centro=True)

# 18. Matemática Q
s = diapositiva("Q-Learning: la actualización", "La tabla Q guarda cuánto conviene cada acción en cada estado (180 × 3)")
formula(s, r"Q(s,a)\leftarrow Q(s,a)+\alpha\,[\,r+\gamma\,\max_{a'}Q(s',a')-Q(s,a)\,]", 1.0, 1.9, 11.3, 0.9)
tarjetas(s, [("α = 0,1", "Cuánto corrige con cada experiencia."), ("γ = 0,95", "Cuánto le importa el futuro."),
             ("ε: 1 → 0,05", "Primero explora; después explota lo aprendido."), ("Ejemplo", "Q=2, r=1, máx=4 → 2 + 0,1·(1+3,8−2) = 2,28")], 3.2, 2.3)
texto(s, 0.6, 5.9, 12.1, 0.8, f"{n(RL['hiperparametros']['episodios'], 0)} episodios. Hiperparámetros elegidos en días de validación, nunca en prueba.", 17, centro=True)

# 19. Entrenamiento
s = diapositiva("El agente aprende progresivamente", "Recompensa por episodio (5 semillas) y reducción de la exploración")
imagen(s, "rl_01_aprendizaje", 0.5, 1.75, 12.3, 5.15)

# 20. Antes y después
s = diapositiva("Antes y después del entrenamiento", "Día laborable representativo (franjas rojas = suministro restringido)")
imagen(s, "rl_04_jornada", 0.4, 1.65, 12.5, 5.4)

# 21. Comparación de estrategias
s = diapositiva("Comparación de estrategias", f"{RL['dias']['prueba']} días no vistos, mismas condiciones, 0 violaciones de restricciones")
tabla(s, [["Estrategia", "Recompensa", "Satisfecha %", "Insatisfecha kWh/día", "Desperdicio kWh/día", "Costo/día"]] +
      [[k, n(v["recompensa"]), n(v["demanda_satisfecha_pct"]), n(v["insatisfecha_kwh"], 0), n(v["desperdicio_kwh"], 0), n(v["costo"], 0)] for k, v in RL["comparacion"].items()],
      0.6, 1.85, 12.1, [3.6, 1.6, 1.7, 2, 1.9, 1.3], 15, 0.45)
caja(s, 0.6, 5.7, 12.1, 1.1)
texto(s, 0.85, 5.75, 11.7, 1.0, f"Las {RL['semillas_que_superan_heuristica']} semillas superan a la mejor regla, pero la ventaja es **modesta**: gana por desperdiciar y gastar menos, no por cubrir más demanda.", 18, vi=MSO_ANCHOR.MIDDLE)

# 22. Tres modelos
q = RL["comparacion"]["Q-Learning entrenado"]
s = diapositiva("Los tres modelos, cada uno en lo suyo", "No se ordenan en un ranking: sus métricas no son comparables")
tabla(s, [["", "Regresión lineal", "K-Means", "Q-Learning"],
          ["Tipo", "Supervisado", "No supervisado", "Por refuerzo"],
          ["Pregunta", "¿Cuánto se consumirá?", "¿Qué patrones hay?", "¿Cuánto suministrar?"],
          ["Resultado", f"MAE {n(REG['prueba']['Regresión lineal']['MAE'])} kWh", "3 niveles, silueta 0,42", f"{n(q['demanda_satisfecha_pct'], 1)} % demanda cubierta"],
          ["Fortaleza", "Simple y explicable", "No necesita etiquetas", "Piensa en el futuro"],
          ["Debilidad", "Solo relaciones lineales", "Hay que elegir K", "Depende del simulador"]], 0.6, 1.9, 12.1, [2.2, 3.3, 3.3, 3.3], 16, 0.62)

# 23. Conclusiones
s = diapositiva("Conclusiones y limitaciones")
tarjetas(s, [("Conclusiones", ["La hora anterior es el dato más valioso para predecir.", "La demanda alta se asocia a la actividad (hora y día).", "El agente aprende, pero una regla sencilla queda cerca."]),
             ("Limitaciones", ["5 edificios y un solo año.", "Predicción a una hora con datos observados.", "El entorno energético es simulado.", "Año y pisos casi sin dato en la muestra."]),
             ("Mejoras", ["Un modelo por edificio.", "Más edificios y años; horizonte de 24 h.", "Estados más finos y batería más realista."])], 1.6, 5.0, tam=18, tam_titulo=22)

# 24. Referencias
s = diapositiva("Referencias · ¿Preguntas?")
texto(s, 0.6, 1.5, 12.1, 4.8, [
    "Géron, A. (2022). Hands-on machine learning with Scikit-Learn, Keras, and TensorFlow (3rd ed.). O'Reilly.",
    "James, G., Witten, D., Hastie, T., Tibshirani, R., & Taylor, J. (2023). An introduction to statistical learning: With applications in Python. Springer.",
    "Sutton, R. S., & Barto, A. G. (2018). Reinforcement learning: An introduction (2nd ed.). MIT Press.",
    "Howard, A. et al. (2019). ASHRAE – Great Energy Predictor III. Kaggle.",
    "Miller, C. et al. (2020). The Building Data Genome Project 2. Scientific Data, 7, 368."], 17)
texto(s, 0.6, 6.3, 12.1, 0.8, "github.com/clarisscadima/repositorio-TI26-Gutierrez · Desarrollado con asistencia de IA", 15, AZUL, centro=True)

prs.core_properties.author = "Bricely Clariss Gutierrez Cadima"
prs.core_properties.title = "Predicción de demanda de electricidad"
prs.save(RAIZ / "docs" / "presentacion.pptx")
print("presentacion.pptx generada:", len(prs.slides), "diapositivas")

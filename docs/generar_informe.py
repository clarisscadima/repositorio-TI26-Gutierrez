"""Genera docs/informe_final.docx a partir de las métricas y figuras reales del proyecto.

    python docs/generar_informe.py
    powershell -File docs/exportar_pdf.ps1      (requiere Microsoft Word y PowerPoint)
"""
import io
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parents[1]
FIG = RAIZ / "results" / "figures"


def metricas(nombre):
    return json.loads((RAIZ / "results" / "metrics" / f"{nombre}.json").read_text(encoding="utf-8"))


EDA, PRE, REG, KM, RL = (metricas(n) for n in
                         ["eda", "preprocesamiento", "regresion", "kmeans", "q_learning"])


def n(x, d=2):
    """Número con formato español (coma decimal, punto de miles)."""
    return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


AZUL = RGBColor(0x0B, 0x3C, 0x5D)
doc = Document()
seccion = doc.sections[0]
seccion.page_height, seccion.page_width = Cm(27.94), Cm(21.59)
seccion.left_margin = seccion.right_margin = seccion.top_margin = seccion.bottom_margin = Cm(2.5)
normal = doc.styles["Normal"]
normal.font.name, normal.font.size = "Calibri", Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15
for nivel, tam in ((1, 15), (2, 12.5)):
    e = doc.styles[f"Heading {nivel}"]
    e.font.name, e.font.size, e.font.color.rgb = "Calibri", Pt(tam), AZUL
    e.paragraph_format.space_before, e.paragraph_format.space_after = Pt(14), Pt(6)
    e.paragraph_format.keep_with_next = True

contador = {"figura": 0, "tabla": 0}


def campo(parrafo, instruccion, texto=""):
    for tipo, contenido in (("begin", None), (None, instruccion), ("separate", None), ("t", texto), ("end", None)):
        r = parrafo.add_run()
        if tipo == "t":
            r.text = contenido
            continue
        if tipo is None:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = contenido
        else:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tipo)
        r._r.append(el)


def H(texto, nivel=1):
    doc.add_heading(texto, nivel)


def P(texto, justificar=True):
    p = doc.add_paragraph()
    # **negrita** sencilla
    for i, trozo in enumerate(texto.split("**")):
        p.add_run(trozo).bold = i % 2 == 1
    if justificar:
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p


def lista(items, estilo="List Bullet"):
    for t in items:
        p = doc.add_paragraph(style=estilo)
        for i, trozo in enumerate(t.split("**")):
            p.add_run(trozo).bold = i % 2 == 1


def formula(tex, ancho=None):
    fig = plt.figure(figsize=(0.1, 0.1))
    fig.text(0, 0, f"${tex}$", fontsize=13)
    buf = io.BytesIO()
    fig.savefig(buf, dpi=300, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    buf.seek(0)
    from PIL import Image
    w, _ = Image.open(buf).size
    buf.seek(0)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(buf, width=Cm(min(w / 300 * 2.54, 15.5)))


def figura(archivo, titulo, ancho=16.0):
    contador["figura"] += 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / f"{archivo}.png"), width=Cm(ancho))
    c = doc.add_paragraph(style="Caption")
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.add_run(f"Figura {contador['figura']}. {titulo}")
    return contador["figura"]


def tabla(titulo, cabecera, filas, anchos=None, tam=9.5):
    contador["tabla"] += 1
    c = doc.add_paragraph(style="Caption")
    c.add_run(f"Tabla {contador['tabla']}. {titulo}")
    c.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(cabecera))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, v in enumerate(cabecera):
        t.rows[0].cells[j].text = str(v)
    marca = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(marca)
    for fila in filas:
        celdas = t.add_row().cells
        for j, v in enumerate(fila):
            celdas[j].text = str(v)
    for i, fila in enumerate(t.rows):
        no_partir = OxmlElement("w:cantSplit")
        fila._tr.get_or_add_trPr().append(no_partir)
        for j, celda in enumerate(fila.cells):
            if anchos:
                celda.width = Cm(anchos[j])
            for p in celda.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                if i < len(t.rows) - 1 and len(t.rows) <= 14:
                    p.paragraph_format.keep_with_next = True
                for r in p.runs:
                    r.font.size = Pt(tam)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return contador["tabla"]


def salto():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ---------------------------------------------------------------- Portada
def centrado(texto, tam, negrita=False, antes=0, color=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(antes)
    r = p.add_run(texto)
    r.font.size, r.bold = Pt(tam), negrita
    if color:
        r.font.color.rgb = color


centrado("UNIVERSIDAD DEL VALLE", 18, True, 30, AZUL)
centrado("Ingeniería en Sistemas Informáticos", 13)
centrado("Proyecto de Machine Learning (LI22)", 13)
centrado("Predicción de demanda de electricidad", 24, True, 70, AZUL)
centrado("Escenario N.º 6: regresión lineal, K-Means y Q-Learning", 13)
centrado("Dataset: ASHRAE – Great Energy Predictor III (Kaggle)", 12, antes=30)
centrado("Estudiante", 11, True, 90)
centrado("Bricely Clariss Gutierrez Cadima", 13)
centrado("Diciembre de 2026", 12, antes=60)
centrado("Repositorio: github.com/clarisscadima/repositorio-TI26-Gutierrez", 10, antes=10)

nueva = doc.add_section(WD_SECTION.NEW_PAGE)
nueva.footer.is_linked_to_previous = False
pie = nueva.footer.paragraphs[0]
pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
campo(pie, "PAGE", "1")

titulo = doc.add_paragraph()
r = titulo.add_run("Índice de contenido")
r.bold, r.font.size, r.font.color.rgb = True, Pt(15), AZUL
campo(doc.add_paragraph(), 'TOC \\o "1-1" \\h \\z \\u', "Actualizar el índice en Word (F9)")
salto()

# ---------------------------------------------------------------- 1 a 4
H("1. Introducción")
P("La energía eléctrica debe producirse y distribuirse al ritmo en que se consume. Anticipar la demanda "
  "de los edificios permite planificar el suministro, reducir desperdicios y evitar cortes. Este proyecto "
  "aplica tres enfoques de Machine Learning a datos horarios reales de edificios: aprendizaje supervisado "
  "para predecir el consumo, no supervisado para descubrir patrones de demanda y por refuerzo para aprender "
  "una estrategia de distribución en un entorno simulado. El tema es relevante porque anticipar la demanda "
  "ayuda a planificar el suministro de edificios que consumen electricidad de forma continua.")

H("2. Descripción del problema")
P("Un operador necesita decidir, hora a hora, cuánta energía poner a disposición de un conjunto de "
  "edificios. Si entrega de menos, parte de la demanda queda sin atender; si entrega de más, la energía se "
  "desperdicia y aumenta el costo. La demanda cambia con la hora, el día, la época del año, el clima y el "
  "tipo de edificio, y las decisiones de una hora condicionan las siguientes cuando existe almacenamiento.")

H("3. Objetivo general")
P("Desarrollar y evaluar un conjunto de modelos de Machine Learning que estime la demanda eléctrica, "
  "describa sus patrones y aprenda a distribuir recursos energéticos en un entorno simulado.")
H("4. Objetivos específicos")
lista(["Preparar una muestra de datos reales sin fuga de información entre entrenamiento y prueba.",
       "Predecir el consumo de la hora siguiente con regresión lineal múltiple y compararlo con modelos base.",
       "Identificar patrones de demanda baja, media y alta con K-Means.",
       "Diseñar un entorno interactivo y entrenar un agente con Q-Learning, comparándolo con estrategias de referencia.",
       "Interpretar resultados y limitaciones de forma reproducible."])

# ---------------------------------------------------------------- 5 a 7
H("5. Descripción del dataset")
P("Fuente: competición ASHRAE – Great Energy Predictor III en Kaggle (Howard et al., 2019), con lecturas "
  "horarias de 2016 de medidores de edificios no residenciales y residenciales, su ubicación y el clima "
  "(Miller, Arjunan et al., 2020). Por las reglas de la competición los datos no se publican en el repositorio.")
tabla("Archivos originales utilizados", ["Archivo", "Filas", "Columnas", "Contenido"],
      [["train.csv", n(EDA["filas_train"], 0), "4", "Lecturas por edificio, medidor y hora"],
       ["weather_train.csv", "139.773", "9", "Clima horario por sitio"],
       ["building_metadata.csv", "1.449", "6", "Sitio, uso, superficie, año y pisos"]], [4.2, 2.6, 2, 7.2])
P(f"Solo se usa el medidor de electricidad ({n(EDA['por_medidor']['0'], 0)} registros). Las tres tablas se "
  "unen por building_id y por site_id + timestamp, con uniones de muchos a uno verificadas para no multiplicar filas.")
P("**Unidades (verificadas).** Se compararon las lecturas de Kaggle con Building Data Genome Project 2, publicado "
  "por los mismos autores (Miller, Kathirgamanathan et al., 2020). El sitio 0 viene en kBTU (3,412 veces el valor "
  "en kWh) y el sitio 7 en MJ (3,6 veces); los demás coinciden. Los cinco edificios de la muestra coinciden en el "
  "100 % de las horas, por lo que están en kWh.")
P("**Zona horaria (verificada).** En el archivo de clima la temperatura máxima media aparece entre las 19 y las "
  "23 h en los sitios de Estados Unidos. Restando un desfase fijo por sitio (0 h en los europeos; de −5 a −8 h en "
  "los estadounidenses y canadienses), el clima coincide con el de Building Data Genome Project 2 en el 100 % de "
  "las horas comparadas. No se aplica horario de verano.")
P(f"**Muestra.** De {n(EDA['candidatos'], 0)} edificios que cumplen los filtros de calidad (≥ 99 % de horas, "
  "< 1 % de ceros, calculados solo con entrenamiento; sitios no excluidos y presión disponible) se tomó, con una regla "
  "determinista, el edificio de consumo más típico de cada tipo, cada uno de un sitio distinto. Resultado: "
  f"{n(EDA['filas_muestra'], 0)} registros continuos de un año.")
P("**Error detectado en la auditoría.** El filtro excluyó los sitios 0 y 10. El 10 está en kWh (se excluyó sin "
  "necesidad) y el 7, en MJ, debió excluirse. Ningún edificio elegido tiene otra unidad. Con el filtro correcto "
  "la regla habría elegido otros tres edificios; se conserva la muestra para no cambiarla tras conocer resultados.")
tabla("Edificios de la muestra", ["Edificio", "Sitio", "Uso", "Superficie (pies²)", "Consumo medio (kWh/h)"],
      [[e["building_id"], e["site_id"], e["primary_use"], n(e["square_feet"], 0), n(s["mean"], 1)]
       for e, s in zip(EDA["tabla_edificios"], EDA["estadisticas"])], [2, 1.5, 6, 3.2, 3.3])

H("6. Justificación del dataset")
tabla("Cumplimiento de los requisitos mínimos", ["Requisito", "Exigido", "Muestra"],
      [["Registros", "≥ 5.000", n(EDA["filas_muestra"], 0)], ["Columnas", "≥ 13", EDA["columnas_muestra"]],
       ["Variables numéricas", "≥ 10", f"{EDA['numericas']} (9 con variación en la muestra)"],
       ["Variables categóricas", "≥ 3", f"{EDA['categoricas']} (3 con variación)"],
       ["Preprocesamiento necesario", "Sí", "Nulos, fallos de medición, codificación, escalado"]], [5.5, 3, 7.5])
P("Interpretación utilizada: primary_use es una categoría descriptiva; building_id y site_id son "
  "identificadores categóricos; meter queda constante al filtrar electricidad y no se considera útil. Esta "
  "lectura no ha sido confirmada por el docente. El conjunto es adecuado porque contiene consumo real, "
  "clima y características del edificio, y continuidad horaria para los tres enfoques.")

P("**Limitaciones del dataset.** De las 11 columnas numéricas, year_built y floor_count solo tienen dato en uno "
  "de los cinco edificios: en la muestra hay **9 numéricas que varían**, y las 11 corresponden al conjunto unido. "
  "Con un edificio por sitio, site_id y building_id contienen la misma información. Además: muchos nulos en "
  "nubosidad y precipitación, fallos de medición, un solo año y ausencia de feriados y ocupación.")
H("7. Diccionario de variables")
VARIABLES = [
    ["building_id", "categórica (id.)", "int64", "Edificio"], ["site_id", "categórica (id.)", "int64", "Sitio o campus"],
    ["meter", "categórica", "int64", "Tipo de medidor (0 = electricidad)"], ["primary_use", "categórica", "texto", "Uso principal"],
    ["timestamp", "temporal", "datetime", "Fecha y hora local"], ["meter_reading", "numérica (objetivo)", "float64", "Consumo de la hora (kWh)"],
    ["square_feet", "numérica", "int64", "Superficie (pies²)"], ["year_built", "numérica", "float64", "Año de construcción"],
    ["floor_count", "numérica", "float64", "Número de pisos"], ["air_temperature", "numérica", "float64", "Temperatura del aire (°C)"],
    ["dew_temperature", "numérica", "float64", "Temperatura de rocío (°C)"], ["cloud_coverage", "numérica ordinal", "float64", "Nubosidad (oktas)"],
    ["precip_depth_1_hr", "numérica", "float64", "Precipitación en 1 h (mm; −1 = traza)"], ["sea_level_pressure", "numérica", "float64", "Presión (hPa)"],
    ["wind_direction", "numérica circular", "float64", "Dirección del viento (grados)"], ["wind_speed", "numérica", "float64", "Velocidad del viento (m/s)"]]
tabla("Variables originales", ["Variable", "Tipo", "Tipo de dato", "Descripción (unidad)"], VARIABLES, [3.6, 3.4, 2.2, 6.8])
P("Variables generadas (no cuentan para los requisitos): calendario y su forma cíclica, consumo 1, 2, 24 y "
  "168 horas antes, promedio de las 24 horas previas, clima de la hora anterior, grados sobre y bajo 18 °C y "
  "codificación one-hot del uso.")

# ---------------------------------------------------------------- 8 EDA
H("8. Análisis exploratorio")
nul = EDA["nulos_clima_pct"]
P(f"No se encontraron duplicados por llave. En el clima original faltan sobre todo la nubosidad "
  f"({n(nul['cloud_coverage'])} %) y la precipitación ({n(nul['precip_depth_1_hr'])} %); en los edificios, "
  f"year_built ({n(EDA['nulos_edificios_pct']['year_built'])} %) y floor_count "
  f"({n(EDA['nulos_edificios_pct']['floor_count'])} %). En la muestra el consumo tiene "
  f"{EDA['calidad']['nulos_originales']} nulos, {EDA['calidad']['ceros']} ceros y "
  f"{EDA['calidad']['congelados']} horas con valor congelado.")
tabla("Estadísticas descriptivas del consumo por edificio (kWh por hora)",
      ["Edificio", "Media", "Mediana", "Mínimo", "Máximo", "Desv. estándar"],
      [[s["building_id"]] + [n(s[k]) for k in ("mean", "median", "min", "max", "std")] for s in EDA["estadisticas"]])
for archivo, tit, texto in [
    ("eda_01_atipicos", "Diagrama de caja del consumo por edificio",
     "Las escalas difieren mucho entre edificios. Hay un 1,57 % de valores fuera de 1,5·IQR; son en su mayoría demanda real y se conservan."),
    ("eda_02_distribucion", "Distribución del consumo absoluto y relativo",
     "La distribución absoluta mezcla tamaños. Dividir por la mediana de cada edificio permite compararlos."),
    ("eda_03_correlacion", "Matriz de correlación",
     "Temperatura y rocío son muy redundantes. Se omiten year_built y floor_count por ser constantes. La correlación con la superficie refleja diferencias entre solo cinco edificios."),
    ("eda_04_temperatura", "Consumo según temperatura exterior",
     "La relación depende del edificio: positiva en el 618 (r = 0,64), negativa en el 321 (−0,45) y el 746 (−0,40) y casi nula en los demás."),
    ("eda_05_hora_dia", "Perfiles por hora y día de la semana",
     "Hay ciclo diario, pero distinto en cada edificio: el 1316 alcanza el máximo por la tarde-noche. Los laborables superan al fin de semana."),
    ("eda_06_mes_estacion", "Consumo por mes y estación",
     "El consumo relativo medio es algo mayor en invierno (1,17) y otoño (1,14) que en verano (1,09) y primavera (1,07). Todos los sitios son del hemisferio norte."),
    ("eda_07_tipo_sitio", "Consumo por tipo de edificio e intensidad por sitio",
     "Con un edificio por sitio, la comparación geográfica es en realidad una comparación entre estos edificios."),
    ("eda_08_series", "Evolución diaria (la línea separa entrenamiento y prueba)",
     "Los niveles cambian durante el año, lo que dificulta generalizar a meses no vistos."),
    ("eda_09_demanda_alta", "Momentos de demanda elevada (10 % superior de cada edificio)",
     "La demanda alta es mucho más frecuente en horario laboral (23,2 % de las horas) que en fin de semana (3,7 %)."),
]:
    num = figura(archivo, tit, 12.5 if archivo in ("eda_03_correlacion", "eda_08_series") else 15.5)
    P(f"**Figura {num}.** {texto}")

# ---------------------------------------------------------------- 9 preprocesamiento
H("9. Preprocesamiento")
P("Regla principal: para predecir la hora t solo se usa lo conocido al terminar la hora t−1, y todo lo que "
  "se aprende de los datos se calcula con el periodo de entrenamiento (1 de enero a 18 de octubre). La prueba "
  "va del 19 de octubre al 31 de diciembre.")
tabla("Tratamientos aplicados", ["Problema", "Tratamiento", "Justificación"],
      [["Ceros en el consumo", f"Nulo ({PRE['ceros']} h)", "Un edificio operativo no consume 0 kWh"],
       ["Valor idéntico ≥ 24 h", f"Nulo ({PRE['congelados']} h)", "Medidor congelado"],
       ["Ceros y congelados en prueba", "También se anulan (16 ceros)", "Efecto medido en §13"],
       ["Picos > Q3 + 3·IQR", f"Nulo solo en entrenamiento ({PRE['picos_entrenamiento']} h)", "No distorsionar el ajuste sin maquillar la prueba"],
       ["Nulos del clima", "Último valor (≤ 24 h) o mediana de entrenamiento", "La interpolación usaría el futuro"],
       ["year_built, floor_count", "Mediana por uso; no se usan en modelos", "Casi siempre faltan y son constantes"],
       ["primary_use", "One-hot (Education de referencia)", "El modelo necesita números"],
       ["Escalas distintas", "Estandarización dentro del pipeline", "Comparar coeficientes y distancias"],
       ["Duplicados", "Ninguno encontrado", "Verificado por edificio y hora"]], [4, 5.8, 6.2])
formula(r"z = \frac{x-\mu_{entrenamiento}}{\sigma_{entrenamiento}} \qquad x_{sen}=\sin\left(\frac{2\pi v}{P}\right),\ x_{cos}=\cos\left(\frac{2\pi v}{P}\right)")
tabla("Registros en cada etapa", ["Etapa", "Registros"],
      [["Muestra unida", n(PRE["filas"], 0)], ["Con consumo válido", n(PRE["con_consumo"], 0)],
       ["Con historia completa (modelables)", n(PRE["utilizables"], 0)],
       ["  de entrenamiento", n(PRE["entrenamiento"], 0)], ["  de prueba", n(PRE["prueba"], 0)]], [9, 4])
P("Cada edificio se lleva a una rejilla horaria completa antes de calcular retardos, de modo que un hueco "
  "no desplaza las relaciones temporales. Pruebas automáticas verifican que modificar datos futuros no cambia "
  "las variables del pasado.")

# ---------------------------------------------------------------- 10-11 fundamentos
H("10. Fundamentos teóricos")
H("10.1 Aprendizaje supervisado: regresión lineal", 2)
P("Aprende, a partir de ejemplos con respuesta conocida, una función lineal que relaciona las variables "
  "predictoras X con el objetivo Y. Cada coeficiente expresa cuánto cambia la predicción al variar una "
  "predictora manteniendo las demás; no demuestra causalidad (James et al., 2023).")
H("10.2 Aprendizaje no supervisado: K-Means", 2)
P("Agrupa observaciones sin etiquetas. Alterna dos pasos, asignar cada punto al centroide más cercano y "
  "recalcular cada centroide como el promedio de sus puntos, hasta que deja de haber cambios. Funciona mejor "
  "con grupos compactos y requiere elegir K y estandarizar las variables (Géron, 2022).")
H("10.3 Aprendizaje por refuerzo: Q-Learning", 2)
P("Un agente interactúa con un entorno: observa un estado, elige una acción y recibe una recompensa. "
  "Q-Learning estima el valor de cada par estado-acción sin conocer las reglas del entorno y es un método "
  "fuera de política: aprende la política codiciosa mientras explora (Sutton y Barto, 2018).")

H("11. Fundamentos matemáticos")
H("11.1 Regresión lineal", 2)
formula(r"\hat{y}=\beta_0+\beta_1x_1+\beta_2x_2+\cdots+\beta_nx_n")
formula(r"J(\beta)=\frac{1}{m}\sum_{i=1}^{m}(y_i-\hat{y}_i)^2 \qquad \nabla J=-\frac{2}{m}X^{T}(y-X\beta)=0")
formula(r"X^{T}X\,\beta=X^{T}y \ \Rightarrow\ \hat{\beta}=(X^{T}X)^{-1}X^{T}y")
formula(r"MAE=\frac{1}{m}\sum|y-\hat{y}| \quad MSE=\frac{1}{m}\sum(y-\hat{y})^2 \quad RMSE=\sqrt{MSE}")
formula(r"R^2=1-\frac{\sum(y-\hat{y})^2}{\sum(y-\bar{y})^2}")
H("11.2 K-Means", 2)
formula(r"J=\sum_{k=1}^{K}\sum_{x_i\in C_k}\Vert x_i-\mu_k\Vert^2 \qquad d(x,\mu)=\sqrt{\sum_j (x_j-\mu_j)^2}")
formula(r"c_i=\arg\min_k \Vert x_i-\mu_k\Vert^2 \qquad \mu_k=\frac{1}{|C_k|}\sum_{x_i\in C_k}x_i")
formula(r"s(i)=\frac{b(i)-a(i)}{\max\{a(i),\,b(i)\}}")
P("a(i) es la distancia media al propio grupo y b(i) la distancia media al grupo vecino más cercano.")
H("11.3 Q-Learning", 2)
formula(r"Q(s,a)\leftarrow Q(s,a)+\alpha\,[\,r+\gamma\,\max_{a'}Q(s',a')-Q(s,a)\,]")
P("α es la tasa de aprendizaje, γ el factor de descuento, r la recompensa y s' el estado siguiente. El "
  "corchete es el error temporal. En el último paso del episodio el objetivo es solo r. Ejemplo: con "
  "Q = 2, r = 1, max Q(s′) = 4, α = 0,1 y γ = 0,95, el nuevo valor es 2 + 0,1·(1 + 0,95·4 − 2) = 2,28.")

# ---------------------------------------------------------------- 12-13 regresión
H("12. Implementación de la regresión lineal")
P("Librerías: scikit-learn (StandardScaler + LinearRegression en un pipeline), NumPy, pandas y joblib. "
  "Horizonte: una hora hacia adelante, usando el consumo observado hasta t−1 y el clima observado en t−1. "
  "Partición cronológica 80/20 sin barajar. La solución de las ecuaciones normales calculada con NumPy "
  "coincide con la de scikit-learn.")
tabla("Selección de variables con validación temporal dentro del entrenamiento (4 bloques)",
      ["Conjunto", "Variables", "MAE validación (kWh)", "Desv."],
      [[s["conjunto"], s["variables"], n(s["MAE validación (kWh)"], 3), n(s["desv."], 3)] for s in REG["seleccion"]], [7, 2.2, 4, 2])
P(f"Se eligió el conjunto «{REG['conjunto']}» ({len(REG['variables'])} variables): consumo histórico, calendario, "
  "clima previo, superficie y uso. La temperatura entra como grados sobre y bajo 18 °C; temp_prev se excluye por ser combinación exacta de los grados de calor y frío.")

H("13. Evaluación de la regresión lineal")
tabla("Resultados en prueba, sobre exactamente los mismos registros", ["Modelo", "MAE", "MSE", "RMSE", "R²"],
      [[m, n(v["MAE"]), n(v["MSE"]), n(v["RMSE"]), n(v["R2"], 3)] for m, v in REG["prueba"].items()]
      + [["Regresión lineal (entrenamiento)", n(REG["entrenamiento"]["MAE"]), n(REG["entrenamiento"]["MSE"]),
          n(REG["entrenamiento"]["RMSE"]), n(REG["entrenamiento"]["R2"], 3)]], [6.5, 2.3, 2.6, 2.3, 2.3])
tabla("Resultados por edificio en prueba",
      ["Edificio", "MAE modelo", "MAE persist.", "RMSE modelo", "RMSE persist.", "R²"],
      [[e["edificio"], n(e["MAE"]), n(e["MAE persist."]), n(e["RMSE"]), n(e["RMSE persist."]), n(e["R²"])] for e in REG["por_edificio"]])
P(f"La regresión reduce el MAE global un {n(REG['mejora_mae_vs_persistencia'] * 100, 1)} % frente a la persistencia "
  "y más el RMSE. Sin embargo, **la persistencia es mejor en los edificios 321, 746 y 1316**. El error de "
  "entrenamiento y de prueba son similares, sin señales de sobreajuste.")
tabla("Mejora frente a la persistencia con intervalo de confianza del 95 % (bootstrap por días)",
      ["Ámbito", "MAE persist. − MAE regresión", "Inferior", "Superior"],
      [[k, n(v[0]), n(v[1]), n(v[2])] for k, v in REG["intervalo"].items()], [3, 5.5, 2.5, 2.5])
tabla("Diagnóstico con validación dentro del entrenamiento (MAE en kWh)",
      ["Edificio", "Persistencia", "Modelo global", "Modelo por edificio"],
      [[d["edificio"], n(d["persistencia"]), n(d["modelo global"]), n(d["modelo por edificio"])] for d in REG["diagnostico"]], [3, 3.5, 3.5, 4])
P("**Por qué pierde en tres edificios.** En validación, el modelo global ya era peor que la persistencia en esos "
  "tres, mientras que un modelo por edificio la habría superado en los cinco. Un solo juego de coeficientes, "
  "dominado por los edificios grandes de ciclo marcado, no se ajusta a los demás. El modelo final no se cambió "
  "después de ver la prueba. Si en la prueba se incluyen las lecturas en cero evaluables "
  f"({REG['filas_con_ceros']} filas), el MAE es {n(REG['con_ceros']['Regresión lineal']['MAE'])} frente a "
  f"{n(REG['con_ceros']['Persistencia (t−1)']['MAE'])} kWh: la conclusión no cambia.")
figura("sup_01_real_vs_pred", "Valores reales frente a predicciones y distribución del error", 15.5)
figura("sup_02_semana", "Una semana de prueba en el edificio 1048", 15.5)
figura("sup_03_residuos", "Residuos frente a predicción y error por hora", 15.5)
P("La dispersión de los residuos no es uniforme y conservan autocorrelación (0,40 a una hora en el "
  "edificio 1048): queda estructura temporal que el modelo lineal no captura. El mayor error ocurre a las 7 h, "
  "cuando arranca la actividad.")
figura("sup_04_coeficientes", "Coeficientes de mayor magnitud (variables estandarizadas)", 11)
P(f"Intercepto: {n(REG['intercepto'])} kWh (consumo previsto con todas las variables en su promedio). El "
  "consumo de la hora anterior domina; el coeficiente negativo del consumo de dos horas antes actúa como "
  "corrección de tendencia. Al estar correlacionados, estos coeficientes deben leerse en conjunto.")

# ---------------------------------------------------------------- 14-15 K-Means
H("14. Implementación de K-Means")
P("Cada hora de cada edificio se describe con dos variables: carga, la posición del consumo entre los "
  "percentiles 5 y 95 de entrenamiento de su edificio, y cambio, la carga menos la carga media de las 24 "
  "horas previas. Así el tamaño del edificio no determina los grupos. Se estandarizan y se ajusta KMeans "
  "(k-means++, 20 inicios, semilla 42) solo con entrenamiento. No hay etiquetas durante el ajuste.")
tabla("Silueta de distintas alternativas de variables", ["Variables", "K=2", "K=3", "K=4", "K=5"],
      [[k] + [n(v[f"K={i}"], 3) for i in (2, 3, 4, 5)] for k, v in KM["alternativas"].items()], [7, 2, 2, 2, 2])
P("La variable carga sola logra la mayor silueta, pero en una dimensión el algoritmo solo corta intervalos; "
  "carga + cambio añade la dinámica diaria con una separación aún razonable.")

H("15. Evaluación de K-Means")
tabla("Evaluación de K de 2 a 10", ["K", "Inercia", "Silueta", "Estabilidad (ARI)", "Grupo menor"],
      [[e["K"], n(e["inercia"], 0), n(e["silueta"], 3), n(e["estabilidad (ARI)"], 3), n(e["grupo más pequeño"] * 100, 1) + " %"] for e in KM["evaluacion"]])
P("La silueta se calcula sobre una muestra aleatoria de 8.000 horas (semilla 42) por su costo de cálculo; la "
  "estabilidad compara 5 ajustes sobre submuestras del 80 %.")
figura("nosup_01_codo_silueta", "Método del codo, silueta y estabilidad", 15.5)
P("**La silueta es máxima con K=2** (0,54 frente a 0,42). El codo no es nítido: la mayor reducción de inercia "
  "ocurre al pasar de 2 a 3 (32 %) y después es progresiva. Se adopta K=3 porque el escenario plantea tres "
  "niveles, es estable (ARI 0,97) y sus centroides tienen una lectura clara. Es una decisión de interpretación "
  "y no la única partición defendible.")
tabla("Centroides y perfil de los grupos", ["Grupo", "Carga", "Cambio", "Horas", "Consumo medio (kWh)", "Hora mediana", "Fin de semana"],
      [[g, n(KM["centroides"][g]["carga"]), n(KM["centroides"][g]["cambio"]), n(KM["tamanos"][g], 0),
        n(KM["perfil"][g]["consumo_kWh"], 1), n(KM["perfil"][g]["hora_mediana"], 0), n(KM["perfil"][g]["fin_de_semana"] * 100, 1) + " %"]
       for g in ("baja", "media", "alta")])
figura("nosup_02_grupos", "Grupos y centroides en el espacio de variables", 11.5)
figura("nosup_03_tamanos_centroides", "Tamaño de los grupos y valores de los centroides", 15.5)
figura("nosup_04_perfiles", "Consumo, temperatura y reparto horario por grupo", 15.5)
P(f"**Baja:** consumo cercano al mínimo y por debajo del día previo (incluye el 75 % de las horas de 0 a 6 h). "
  f"**Media:** nivel intermedio, parecido al promedio diario. **Alta:** cerca del máximo habitual y muy por "
  f"encima del día previo, sobre todo en laborables. La silueta en prueba es {n(KM['silueta_prueba'], 2)}. No se "
  "usó PCA porque las dos variables permiten graficar el espacio real.")

# ---------------------------------------------------------------- 16-19 RL
H("16. Diseño del entorno energético")
par, dias = RL["parametros"], RL["dias"]
P("Como en el ejemplo del niño que gana ver televisión al terminar la tarea, el agente prueba decisiones, "
  "el entorno responde y la recompensa le indica qué conviene. La demanda real es la suma horaria de los "
  "cinco edificios; el pronóstico es la suma de las predicciones de la regresión. **El agrupamiento de los "
  "edificios bajo un suministro y una batería comunes es una ficción de la simulación**: están en lugares "
  "distintos. Todo lo demás que sigue es simulado.")
tabla("Estado observado (180 combinaciones)", ["Componente", "Niveles", "Cómo se obtiene"],
      [["Demanda esperada", "3", "Pronóstico y umbrales de un K-Means aparte (1 variable)"], ["Reserva", "5", "Batería en tramos de 20 %"],
       ["Bloque horario (tarifa)", "6", "Bloques de 4 horas"], ["Disponibilidad", "2", "Normal o restringida"]], [4.5, 2, 9.5])
tabla("Parámetros simulados", ["Parámetro", "Valor"],
      [["Suministro baja / media / alta (percentiles 20, 55, 90)", " / ".join(n(v, 0) for v in par["suministro"]) + " kWh"],
       ["Capacidad de la batería (3 × (alta − baja))", n(par["capacidad"], 0) + " kWh"], ["Eficiencia de carga", "90 %"],
       ["Tarifa relativa por bloque (0 a 24 h)", " · ".join(n(v, 1) for v in par["precios"])],
       ["Prob. de restricción / recuperación", "8 % / 40 % por hora"], ["Efecto de la restricción", "«alta» se limita a «media»"],
       ["Demanda de referencia", n(par["demanda_referencia"], 0) + " kWh"]], [9.5, 6.5])
P("**Dinámica.** Si el suministro supera la demanda, el excedente carga la batería con pérdidas y lo que no "
  "cabe se desperdicia. Si es menor, la batería cubre la diferencia y lo que falta es demanda insatisfecha. "
  "Así, cada decisión cambia la reserva disponible después. Un episodio dura 24 horas.")
formula(r"r_t=1\cdot[\mathrm{deficit}=0]-\frac{10\cdot\mathrm{deficit}+2\cdot\mathrm{desperdicio}+1\cdot\mathrm{tarifa}\cdot\mathrm{suministro}}{D_{ref}}")
formula(r"r_{24}\ \leftarrow\ r_{24}+0.9\,\frac{\mathrm{reserva}-\mathrm{capacidad}/2}{D_{ref}}")
P("Dejar demanda sin atender se castiga cinco veces más que desperdiciar. El término final evita vaciar la "
  "batería al cierre del día sin consecuencias.")

H("17. Implementación de Q-Learning")
hp = RL["hiperparametros"]
P("Implementación manual con NumPy (src/qlearning.py): tabla Q de 180 × 3 inicializada con valores "
  "diminutos al azar, estrategia ε-greedy con ε de 1,0 a 0,05 (alcanza el mínimo al 80 % del entrenamiento) "
  "y actualización sin término futuro en el estado terminal. El agente nunca observa la demanda real de la "
  "hora sobre la que decide.")
tabla("Búsqueda de hiperparámetros en días de validación (3 semillas)", ["Episodios", "α", "γ", "Recompensa", "Desv."],
      [[n(g["episodios"], 0), n(g["alfa"]), n(g["gamma"]), n(g["recompensa validación"]), n(g["desv."])] for g in RL["rejilla"]])
P(f"Seleccionados: {n(hp['episodios'], 0)} episodios, α = {n(hp['alfa'])}, γ = {n(hp['gamma'])}.")

H("18. Entrenamiento y evaluación de Q-Learning")
P(f"Se entrenó con {dias['entrenamiento']} días completos y se evaluó con {dias['prueba']} días posteriores no "
  f"vistos, con 5 semillas. Se descartaron los días con alguna hora sin dato ({RL['dias_descartados']['entrenamiento']} "
  f"de entrenamiento y {RL['dias_descartados']['prueba']} de prueba). Se visitaron {RL['estados_visitados']} de {RL['estados']} estados (semilla 42).")
figura("rl_01_aprendizaje", "Recompensa por episodio, promedio móvil y evolución de ε", 15.5)
figura("rl_02_progreso", "Progreso de la política según los episodios entrenados", 14)
P("La figura anterior se evalúa en días que forman parte del entrenamiento final: muestra el progreso, no es una "
  "evaluación independiente.")
figura("rl_04_jornada", "Una jornada representativa antes y después de entrenar", 16)
P("El día mostrado es el laborable de prueba con demanda total mediana. Las franjas rojas marcan horas con "
  "suministro restringido.")
figura("rl_05_politica", "Acción preferida según demanda, reserva y bloque horario", 16)

H("19. Comparación de estrategias")
orden = list(RL["comparacion"])
tabla("Promedios diarios en prueba (mismas condiciones para todas)",
      ["Estrategia", "Recompensa", "Satisfecha %", "Insatisf. kWh", "Desperd. kWh", "Costo", "Violaciones"],
      [[k, n(v["recompensa"]), n(v["demanda_satisfecha_pct"]), n(v["insatisfecha_kwh"], 0), n(v["desperdicio_kwh"], 0),
        n(v["costo"], 0), n(v["violaciones"], 0)] for k, v in ((k, RL["comparacion"][k]) for k in orden)],
      [4.6, 2.1, 2, 2, 2, 1.7, 1.8], tam=9)
tabla("Descomposición de la recompensa media diaria",
      ["Estrategia", "Cobertura", "Déficit", "Desperdicio", "Costo", "Reserva", "Total"],
      [[k, n(v["r_cobertura"]), n(v["r_deficit"]), n(v["r_desperdicio"]), n(v["r_costo"]), n(v["r_reserva"]), n(v["recompensa"])]
       for k, v in RL["comparacion"].items()], [4.6, 2, 1.9, 2, 1.8, 1.8, 1.8], tam=9)
P("**Recompensa, demanda cubierta y costo no miden lo mismo.** El costo resta unos 25 puntos a todas las "
  "estrategias, por eso el total es negativo. Una estrategia puede costar menos solo por entregar menos energía "
  "(la fija media es la más barata y la que más demanda deja sin atender). El costo está en unidades de tarifa "
  "relativa, no en dinero.")
figura("rl_03_comparacion", "Comparación de estrategias", 14)
q = RL["comparacion"]["Q-Learning entrenado"]
h = RL["comparacion"]["Heurística: tarifa"]
P(f"El agente entrenado supera al agente sin entrenar y a las estrategias aleatoria y fijas. Las "
  f"{RL['semillas_que_superan_heuristica']} semillas superan a la mejor heurística (desviación entre semillas "
  f"{n(q['desv_recompensa'])}), pero la ventaja es **modesta** ({n(q['recompensa'] - h['recompensa'])} puntos) y viene "
  f"de desperdiciar menos y suministrar a menor costo. No cubre más demanda ({n(q['demanda_satisfecha_pct'])} % frente a "
  f"{n(h['demanda_satisfecha_pct'])} %). La heurística no está optimizada.")

# ---------------------------------------------------------------- 20-26
H("20. Comparación de los tres enfoques")
tabla("Cada algoritmo se evalúa según su propósito", ["Algoritmo", "Pregunta", "Salida", "Resultado propio"],
      [["Regresión lineal", "¿Cuánto se consumirá?", "kWh", f"MAE {n(REG['prueba']['Regresión lineal']['MAE'])} kWh; R² {n(REG['prueba']['Regresión lineal']['R2'], 3)}"],
       ["K-Means", "¿Qué patrones hay?", "Grupo", "3 grupos; silueta 0,42"],
       ["Q-Learning", "¿Cuánto suministrar?", "Acción", f"Satisface {n(q['demanda_satisfecha_pct'], 1)} % de la demanda simulada"]], [3.5, 4, 2, 6.5])
P("Las métricas no son comparables entre sí. Los enfoques se encadenan: la regresión anticipa la demanda, "
  "K-Means traduce niveles continuos en categorías y Q-Learning decide considerando consecuencias futuras. "
  "Los umbrales y el modelo se ajustan solo con entrenamiento; las predicciones usadas para entrenar al "
  "agente son dentro de muestra, mientras que las de evaluación corresponden a días no vistos.")
figura("comp_01_resumen", "Resumen de resultados por enfoque", 16)

H("21. Interpretación de resultados")
lista(["El consumo de la hora anterior contiene casi toda la información útil a una hora vista: sin historia, el error de validación se multiplica por casi cuatro.",
       "Clima y edificio aportan poco una vez conocido el consumo reciente, aunque podrían importar en horizontes más largos.",
       "La demanda alta, media y baja se asocia más con la actividad (hora y día) que con la temperatura en esta muestra.",
       "En la simulación, el agente reduce déficit y desperdicio, pero una regla sencilla queda cerca y cubre la misma demanda."])
H("22. Conclusiones")
lista(["Se construyó un flujo reproducible desde los archivos originales hasta los tres modelos, con pruebas automáticas.",
       f"La regresión lineal obtiene MAE {n(REG['prueba']['Regresión lineal']['MAE'])} kWh y mejora modestamente a la persistencia en conjunto, no en todos los edificios.",
       "K-Means describe tres niveles de demanda interpretables, con separación moderada.",
       "Q-Learning aprende una política muy superior a no entrenar y modestamente superior a reglas simples, dentro de la simulación."], "List Number")
H("23. Limitaciones")
lista(["Cinco edificios con series casi completas: hay sesgo de selección y no se puede generalizar.",
       "Un solo año; la prueba cubre únicamente otoño e invierno.",
       "Predicción a una hora con clima y consumo observados, no pronosticados.",
       "El filtro de sitios de la muestra tuvo un error (ver §5) y year_built y floor_count casi no aportan.",
       "No se sabe si los medidores aplican horario de verano; el clima se alineó como lo publican los autores.",
       "El entorno de refuerzo no es una red eléctrica real: batería, tarifas, restricciones y recompensa son supuestos.",
       "La ventaja del agente depende de los parámetros de la recompensa y de la calidad de la regla comparada."])
H("24. Posibles mejoras")
lista(["Un modelo de regresión por edificio o con interacciones entre edificio, hora y temperatura.",
       "Validación con más edificios y más de un año; horizontes de 24 horas con pronóstico meteorológico.",
       "Variables de feriados y calendario académico.",
       "Estados más finos o aproximación de funciones; límites de potencia y degradación de la batería.",
       "Análisis de sensibilidad de las tarifas y pesos de la recompensa."])
H("25. Reproducibilidad y uso de inteligencia artificial")
P("El código, los seis notebooks y las pruebas están en el repositorio; la semilla es 42 y las versiones "
  "figuran en requirements.txt. El proyecto se ejecutó de nuevo desde un clon limpio y las métricas "
  "coincidieron. **El desarrollo del código, los análisis y la redacción se realizaron con asistencia de un "
  "asistente de inteligencia artificial**, a partir de las especificaciones de la estudiante, quien es "
  "responsable de revisar, comprender y defender el trabajo.")
H("26. Evidencias de ejecución")
P("Salida real de las pruebas y de la demostración de los tres modelos con los modelos guardados:", False)
for linea in (RAIZ / "results" / "metrics" / "evidencias_ejecucion.txt").read_text(encoding="utf-8").splitlines():
    p = doc.add_paragraph()
    p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(0), 1.0
    r = p.add_run(linea)
    r.font.name, r.font.size = "Consolas", Pt(8)
H("27. Referencias bibliográficas")
for ref in [
    "Géron, A. (2022). _Hands-on machine learning with Scikit-Learn, Keras, and TensorFlow: Concepts, tools, and techniques to build intelligent systems_ (3rd ed.). O'Reilly Media.",
    "Howard, A., Balbach, C., Miller, C., Haberl, J., Gowri, K., & Dane, S. (2019). _ASHRAE – Great Energy Predictor III_ [Conjunto de datos]. Kaggle. https://www.kaggle.com/competitions/ashrae-energy-prediction",
    "James, G., Witten, D., Hastie, T., Tibshirani, R., & Taylor, J. (2023). _An introduction to statistical learning: With applications in Python_. Springer. https://doi.org/10.1007/978-3-031-38747-0",
    "Miller, C., Arjunan, P., Kathirgamanathan, A., Fu, C., Roth, J., Park, J. Y., Balbach, C., Gowri, K., Nagy, Z., Fontanini, A. D., & Haberl, J. (2020). The ASHRAE Great Energy Predictor III competition: Overview and results. _Science and Technology for the Built Environment, 26_(10), 1427–1447. https://doi.org/10.1080/23744731.2020.1795514",
    "Miller, C., Kathirgamanathan, A., Picchetti, B., Arjunan, P., Park, J. Y., Nagy, Z., Raftery, P., Hobson, B. W., Shi, Z., & Meggers, F. (2020). The Building Data Genome Project 2, energy meter data from the ASHRAE Great Energy Predictor III competition. _Scientific Data, 7_, Article 368. https://doi.org/10.1038/s41597-020-00712-x",
    "Sutton, R. S., & Barto, A. G. (2018). _Reinforcement learning: An introduction_ (2nd ed.). MIT Press.",
]:
    p = doc.add_paragraph()
    import re
    for k, trozo in enumerate(re.split(r"(?<![A-Za-z0-9/])_|_(?![A-Za-z0-9])", ref)):
        p.add_run(trozo).italic = k % 2 == 1
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(1.27), Cm(-1.27)

doc.core_properties.author = "Bricely Clariss Gutierrez Cadima"
doc.core_properties.title = "Predicción de demanda de electricidad"
doc.save(RAIZ / "docs" / "informe_final.docx")
print(f"informe_final.docx generado: {contador['figura']} figuras, {contador['tabla']} tablas")

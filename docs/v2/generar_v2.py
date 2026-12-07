"""Documentos de la versión 2: copia de los documentos estables + anexo con la mejora.

No modifica docs/informe_final.* ni docs/presentacion.*; escribe solo en docs/v2/.
    python docs/v2/generar_v2.py
    powershell -File docs/v2/exportar_v2.ps1
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_BREAK
from docx.shared import Cm, Pt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt as PtP

RAIZ = Path(__file__).resolve().parents[2]
SALIDA = RAIZ / "docs" / "v2"
M = json.loads((RAIZ / "results" / "v2" / "metrics" / "mejora.json").read_text(encoding="utf-8"))
FIGURA = RAIZ / "results" / "v2" / "figures" / "v2_01_mae_edificio.png"


def n(x, d=2):
    return f"{x:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


p1, p2, per = M["prueba"]["Versión 1"], M["prueba"]["Versión 2"], M["prueba"]["Persistencia"]
mejora_pct = 100 * (1 - p2["MAE"] / p1["MAE"])
cv = {f["conjunto"]: f for f in M["validacion"]}
rl = M["rl"]
ic = M["intervalos"]

TABLA_REQUISITOS = [["Recuento", "Versión 1", "Versión 2"]] + [
    [k, v["versión 1"], v["versión 2"]] for k, v in M["requisitos"].items()]
TABLA_VALIDACION = [["Conjunto (validación en entrenamiento)", "Variables", "MAE", "Gana a persist. (de 5)"]] + [
    [f["conjunto"], f["variables"], n(f["MAE validación"], 3), f["edificios donde gana a persistencia"]] for f in M["validacion"]]
TABLA_PRUEBA = [["Modelo (prueba, mismas filas)", "MAE", "RMSE", "R²"]] + [
    [k, n(v["MAE"]), n(v["RMSE"]), n(v["R2"], 3)] for k, v in M["prueba"].items()]
TABLA_EDIFICIO = [["Edificio", "Persistencia", "Versión 1", "Versión 2"]] + [
    [int(e["building_id"]), n(e["persistencia"]), n(e["v1"]), n(e["v2"])] for e in M["por_edificio"]]
TABLA_RL = [["Estrategia", "Recompensa", "Satisfecha %", "Desperdicio kWh/día", "Costo/día"]] + [
    [k, n(v["recompensa"]), n(v["demanda_satisfecha_pct"]), n(v["desperdicio_kwh"], 0), n(v["costo"], 0)] for k, v in rl.items()]

CONCLUSION_REQUISITO = (
    "Las variables generadas no cambian las columnas originales: en la muestra siguen variando "
    f"{M['requisitos']['Numéricas originales que varían en la muestra']['versión 2']} numéricas y hay una sola categórica "
    "descriptiva original. Si el docente exige variables originales, la versión 2 no resuelve el requisito.")
CONCLUSION_REGRESION = (
    f"El error medio baja de {n(p1['MAE'])} a {n(p2['MAE'])} kWh ({n(mejora_pct, 1)} %; IC 95 % de la diferencia "
    f"{n(ic['v1 − v2'][1])} a {n(ic['v1 − v2'][2])}). Casi toda la mejora viene de las interacciones por edificio "
    f"(validación {n(cv['v1 + interacciones por edificio']['MAE validación'], 3)}); las variables nuevas sin ellas apenas "
    f"cambian el error ({n(cv['v1 (referencia)']['MAE validación'], 3)} → {n(cv['v1 + numéricas + categóricas']['MAE validación'], 3)}).")
CONCLUSION_RL = (
    f"Con el nuevo pronóstico el agente obtiene {n(rl['v2 · Q-Learning']['recompensa'])} frente a "
    f"{n(rl['v1 · Q-Learning']['recompensa'])} en v1: no mejora. Supera a la heurística en {M['rl_semillas_ganan']} de 5 semillas.")


def anexo_informe():
    doc = Document(RAIZ / "docs" / "informe_final.docx")
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def parrafo(t):
        doc.add_paragraph(t).alignment = 3

    def tabla(datos):
        t = doc.add_table(rows=len(datos), cols=len(datos[0]))
        t.style = "Light Grid Accent 1"
        for i, fila in enumerate(datos):
            for j, v in enumerate(fila):
                c = t.cell(i, j)
                c.text = str(v)
                for p in c.paragraphs:
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.keep_with_next = i < len(datos) - 1
                    for r in p.runs:
                        r.font.size = Pt(9)
        doc.add_paragraph()

    doc.add_heading("Anexo A. Versión 2: ingeniería de características", 1)
    parrafo("Experimento complementario sobre el mismo dataset, sin datos externos. El cuerpo del informe describe la "
            "versión 1. Advertencia: el periodo de prueba ya se había observado en la versión 1; la selección se hizo solo "
            "con validación dentro del entrenamiento, pero la comparación en prueba no es una evaluación virgen.")
    doc.add_heading("A.1 Variables generadas", 2)
    parrafo("Numéricas: humedad relativa (fórmula de Magnus; Alduchov y Eskridge, 1996), diferencia temperatura-rocío, "
            "componentes este y norte del viento, temperatura media de 24 h, cambio de temperatura, cambio de consumo, "
            "desviación de 24 h y media semanal del consumo. Categóricas: franja horaria, tipo de día, estación, tamaño del "
            "edificio, confort térmico, estado del cielo, lluvia y dirección del viento. Las meteorológicas usan la hora "
            "anterior y marcan «sin dato» cuando el valor original faltaba.")
    doc.add_heading("A.2 Efecto sobre el requisito del dataset", 2)
    tabla(TABLA_REQUISITOS)
    parrafo(CONCLUSION_REQUISITO)
    doc.add_heading("A.3 Regresión lineal", 2)
    tabla(TABLA_VALIDACION)
    parrafo("Se aplicó la regla fijada de antemano (menor error de validación). El conjunto con interacciones solamente "
            "es más simple y queda muy cerca. Se excluyen las columnas que son combinaciones exactas de otras (entre ellas, tipo de día y tamaño).")
    tabla(TABLA_PRUEBA)
    tabla(TABLA_EDIFICIO)
    doc.add_picture(str(FIGURA), width=Cm(14))
    parrafo(CONCLUSION_REGRESION)
    parrafo(f"Frente a la persistencia, la versión 2 todavía pierde en el edificio 1316 y empata en el 746 "
            f"(IC 95 % de {n(ic['persistencia − v2 (746)'][1])} a {n(ic['persistencia − v2 (746)'][2])} kWh).")
    doc.add_heading("A.4 K-Means", 2)
    tabla([["Variables", "K=2", "K=3", "K=4"]] + [[k] + [n(v[f"silueta K={i}"], 3) for i in (2, 3, 4)]
                                                 for k, v in M["kmeans_siluetas"].items()])
    parrafo("Ninguna alternativa mejora la silueta con K=3: K-Means no se modifica.")
    doc.add_heading("A.5 Q-Learning", 2)
    tabla(TABLA_RL)
    parrafo(CONCLUSION_RL)
    doc.add_heading("A.6 Referencia adicional", 2)
    p = doc.add_paragraph("Alduchov, O. A., & Eskridge, R. E. (1996). Improved Magnus form approximation of saturation "
                          "vapor pressure. ")
    p.add_run("Journal of Applied Meteorology, 35").italic = True
    p.add_run("(4), 601–609.")
    p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(1.27), Cm(-1.27)
    doc.save(SALIDA / "informe_final_v2.docx")


def anexo_presentacion():
    prs = Presentation(RAIZ / "docs" / "presentacion.pptx")
    azul, gris, claro = RGBColor(0x0B, 0x3C, 0x5D), RGBColor(0x33, 0x3F, 0x48), RGBColor(0xF1, 0xF5, 0xF8)

    def texto(s, y, h, t, tam=18, color=gris, negrita=False):
        f = s.shapes.add_textbox(Inches(0.6), Inches(y), Inches(12.1), Inches(h)).text_frame
        f.word_wrap = True
        f.text = t
        f.paragraphs[0].runs[0].font.size = PtP(tam)
        f.paragraphs[0].runs[0].font.color.rgb = color
        f.paragraphs[0].runs[0].font.bold = negrita

    def tabla(s, datos, y, anchos, tam=14, alto=0.42):
        t = s.shapes.add_table(len(datos), len(datos[0]), Inches(0.6), Inches(y), Inches(sum(anchos)),
                               Inches(alto * len(datos))).table
        for j, a in enumerate(anchos):
            t.columns[j].width = Inches(a)
        for i, fila in enumerate(datos):
            for j, v in enumerate(fila):
                c = t.cell(i, j)
                c.text = str(v)
                c.fill.solid()
                c.fill.fore_color.rgb = azul if i == 0 else claro
                r = c.text_frame.paragraphs[0].runs[0]
                r.font.size, r.font.bold = PtP(tam), i == 0
                r.font.color.rgb = RGBColor(255, 255, 255) if i == 0 else gris

    def nueva(titulo):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        texto(s, 0.3, 0.7, titulo, 30, azul, True)
        return s

    s = nueva("Anexo · Versión 2: ¿resuelve el requisito?")
    tabla(s, TABLA_REQUISITOS, 1.4, [8.1, 2, 2], 15)
    texto(s, 4.9, 1.8, CONCLUSION_REQUISITO, 20)

    s = nueva("Anexo · Versión 2: regresión")
    tabla(s, TABLA_PRUEBA, 1.3, [6.1, 2, 2, 2])
    s.shapes.add_picture(str(FIGURA), Inches(0.6), Inches(3.2), height=Inches(2.9))
    f = s.shapes.add_textbox(Inches(7.2), Inches(3.3), Inches(5.5), Inches(3.5)).text_frame
    f.word_wrap = True
    f.text = (f"Error medio {n(mejora_pct, 1)} % menor que en v1. La causa principal son las interacciones por edificio, "
              "no las variables nuevas. Aún pierde con la persistencia en el edificio 1316.")
    f.paragraphs[0].runs[0].font.size = PtP(18)

    s = nueva("Anexo · Versión 2: K-Means y Q-Learning")
    tabla(s, TABLA_RL, 1.4, [4.1, 2, 2, 2.4, 1.6])
    texto(s, 4.2, 0.8, CONCLUSION_RL, 19)
    texto(s, 5.3, 0.8, "K-Means no cambia: ninguna variable nueva mejora la silueta con K=3.", 19)
    prs.save(SALIDA / "presentacion_v2.pptx")


SALIDA.mkdir(parents=True, exist_ok=True)
anexo_informe()
anexo_presentacion()
print("Documentos v2 generados en docs/v2/")

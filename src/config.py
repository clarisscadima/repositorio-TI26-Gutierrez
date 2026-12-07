"""Configuración común del proyecto: rutas, semilla, muestreo y partición temporal."""
from pathlib import Path

SEMILLA = 42

RAIZ = Path(__file__).resolve().parents[1]
CRUDOS = RAIZ / "data" / "raw"
PROCESADOS = RAIZ / "data" / "processed"
FIGURAS = RAIZ / "results" / "figures"
METRICAS = RAIZ / "results" / "metrics"
MODELOS = RAIZ / "models"

# Partición cronológica: ~80 % entrenamiento (1-ene a 18-oct) y ~20 % prueba (19-oct a 31-dic).
INICIO_PRUEBA = "2016-10-19"

# Desfase (horas) que convierte el clima de Kaggle (UTC) a la hora local estándar de cada sitio.
# Verificado: con este desfase el clima coincide con el de Building Data Genome Project 2 en el
# 100 % de las horas comparadas (ver src/verificar_fuentes.py). No se aplica horario de verano.
DESFASE_CLIMA = {0: -5, 1: 0, 2: -7, 3: -5, 4: -8, 5: 0, 6: -5, 7: -5,
                 8: -5, 9: -6, 10: -7, 11: -5, 12: 0, 13: -6, 14: -5, 15: -5}

# Unidades comprobadas contra BDG2: el sitio 0 viene en kBTU (razón 3,412) y el 7 en MJ (3,6).
SITIOS_NO_KWH = (0, 7)
# Filtro con el que se construyó la muestra. NOTA (auditoría): excluye el 10, que sí está en kWh,
# y no excluye el 7. Ningún edificio elegido pertenece a un sitio con otra unidad; se conserva para
# no cambiar de muestra después de conocer los resultados.
SITIOS_EXCLUIDOS = (0, 10)

# Tipos de uso de la muestra (los 4 más frecuentes entre los candidatos; Educación aporta 2).
USOS_MUESTRA = ["Education", "Education", "Office", "Public services",
                "Entertainment/public assembly"]

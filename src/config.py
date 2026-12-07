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

# Zona horaria de cada sitio de Kaggle, tomada de los metadatos de Building Data Genome Project 2
# (columnas site_id_kaggle y timezone). El clima del archivo de Kaggle viene en UTC.
ZONAS_HORARIAS = {
    0: "US/Eastern", 1: "Europe/London", 2: "US/Mountain", 3: "US/Eastern",
    4: "US/Pacific", 5: "Europe/London", 6: "US/Eastern", 7: "US/Eastern",
    8: "US/Eastern", 9: "US/Central", 10: "US/Mountain", 11: "US/Eastern",
    12: "Europe/Dublin", 13: "US/Central", 14: "US/Eastern", 15: "US/Eastern",
}

# Sitios cuyas lecturas figuran en kBTU (Miller et al., 2020, tabla 4): no se mezclan con kWh.
SITIOS_KBTU = (0, 10)

# Tipos de uso de la muestra (los 4 más frecuentes entre los candidatos; Educación aporta 2).
USOS_MUESTRA = ["Education", "Education", "Office", "Public services",
                "Entertainment/public assembly"]

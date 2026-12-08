# -*- coding: utf-8 -*-
"""
Dashboard interactivo: Significant Earthquakes 1965–2016
Tarea 4 - Programación para el Análisis de Datos
"""

from pathlib import Path
import warnings

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy.stats import ttest_ind

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------
st.set_page_config(
    page_title="Dashboard de terremotos 1965–2016",
    page_icon="🌎",
    layout="wide",
)

st.title("🌎 Análisis interactivo de terremotos significativos (1965–2016)")
st.markdown(
    """
    **Dataset:** *Significant Earthquakes 1965–2016* — registros asociados al
    Servicio Geológico de Estados Unidos (USGS), distribuidos mediante Kaggle.

    Este tablero permite explorar la distribución de los eventos, sus magnitudes,
    profundidades y evolución temporal. Los resultados corresponden únicamente
    a los registros incluidos en el archivo y no representan por sí solos una
    estimación del riesgo sísmico de una región.
    """
)

# ---------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta_archivo: str) -> pd.DataFrame:
    datos = pd.read_csv(ruta_archivo)

    # Interpretación de fechas del archivo (formato mes/día/año).
    # La mayoría de las fechas están en formato mes/día/año; tres registros
    # vienen en formato ISO con hora y zona UTC. Se contemplan ambos formatos.
    fechas = pd.to_datetime(datos["Date"], format="%m/%d/%Y", errors="coerce")
    faltantes_fecha = fechas.isna()
    if faltantes_fecha.any():
        fechas.loc[faltantes_fecha] = pd.to_datetime(
            datos.loc[faltantes_fecha, "Date"], errors="coerce", utc=True
        ).dt.tz_localize(None)
    datos["Date"] = fechas
    datos["Year"] = datos["Date"].dt.year

    for columna in ["Magnitude", "Depth", "Latitude", "Longitude"]:
        datos[columna] = pd.to_numeric(datos[columna], errors="coerce")

    # Categorías de profundidad utilizadas para comparar los eventos.
    datos["Depth_Category"] = pd.cut(
        datos["Depth"],
        bins=[-np.inf, 70, 300, np.inf],
        labels=["Superficial (≤70 km)", "Intermedio (70–300 km)", "Profundo (>300 km)"],
        right=True,
    )
    return datos


nombre_csv = "Terremotos_significativos_1965-2016.csv"
ruta_csv = Path(__file__).parent / nombre_csv

if not ruta_csv.exists():
    st.error(
        f"No se encontró el archivo `{nombre_csv}`. "
        "Verifica que el CSV esté en la misma carpeta que app.py."
    )
    st.stop()

df = cargar_datos(str(ruta_csv))
df = df.dropna(subset=["Date", "Year"])

if df.empty:
    st.error("El archivo no contiene registros con fechas válidas.")
    st.stop()

# ---------------------------------------------------------------------
# Filtros laterales
# ---------------------------------------------------------------------
st.sidebar.header("🔎 Filtros del análisis")

tipos_disponibles = sorted(df["Type"].dropna().unique().tolist())
tipos_seleccionados = st.sidebar.multiselect(
    "Tipo de evento",

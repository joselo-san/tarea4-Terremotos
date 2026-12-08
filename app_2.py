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
    options=tipos_disponibles,
    default=tipos_disponibles,
)

anio_min = int(df["Year"].min())
anio_max = int(df["Year"].max())
rango_anios = st.sidebar.slider(
    "Periodo de registro",
    min_value=anio_min,
    max_value=anio_max,
    value=(anio_min, anio_max),
    step=1,
)

mag_min = float(df["Magnitude"].min())
mag_max = float(df["Magnitude"].max())
rango_magnitud = st.sidebar.slider(
    "Rango de magnitud",
    min_value=float(np.floor(mag_min * 10) / 10),
    max_value=float(np.ceil(mag_max * 10) / 10),
    value=(float(np.floor(mag_min * 10) / 10), float(np.ceil(mag_max * 10) / 10)),
    step=0.1,
)

prof_min = float(df["Depth"].min())
prof_max = float(df["Depth"].max())
rango_profundidad = st.sidebar.slider(
    "Rango de profundidad (km)",
    min_value=float(np.floor(prof_min)),
    max_value=float(np.ceil(prof_max)),
    value=(float(np.floor(prof_min)), float(np.ceil(prof_max))),
    step=10.0,
)

estados = sorted(df["Status"].dropna().unique().tolist())
estados_seleccionados = st.sidebar.multiselect(
    "Estado del registro",
    options=estados,
    default=estados,
)

# Aplicación conjunta de filtros
filtrado = df[
    df["Type"].isin(tipos_seleccionados)
    & df["Year"].between(rango_anios[0], rango_anios[1])
    & df["Magnitude"].between(rango_magnitud[0], rango_magnitud[1])
    & df["Depth"].between(rango_profundidad[0], rango_profundidad[1])
    & df["Status"].isin(estados_seleccionados)
].copy()

st.sidebar.caption(
    f"Registros seleccionados: {len(filtrado):,} de {len(df):,}"
)

if filtrado.empty:
    st.warning("No hay registros que coincidan con los filtros seleccionados. Modifica uno o más filtros.")
    st.stop()

# ---------------------------------------------------------------------
# Indicadores principales
# ---------------------------------------------------------------------
st.subheader("📌 Indicadores del conjunto filtrado")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Eventos registrados", f"{len(filtrado):,}")
col2.metric("Magnitud promedio", f"{filtrado['Magnitude'].mean():.2f}")
col3.metric("Profundidad promedio", f"{filtrado['Depth'].mean():.2f} km")
col4.metric("Magnitud máxima", f"{filtrado['Magnitude'].max():.2f}")

st.caption(
    f"Periodo seleccionado: {rango_anios[0]}–{rango_anios[1]} | "
    f"Tipos incluidos: {len(tipos_seleccionados)} | "
    f"Estados incluidos: {len(estados_seleccionados)}"
)

# ---------------------------------------------------------------------
# Gráficos interactivos
# ---------------------------------------------------------------------
st.subheader("📊 Visualizaciones")

g1, g2 = st.columns(2)

with g1:
    conteo_tipo = (
        filtrado["Type"].value_counts().rename_axis("Tipo de evento")
        .reset_index(name="Cantidad")
    )
    fig_tipo = px.bar(
        conteo_tipo,
        x="Tipo de evento",
        y="Cantidad",
        color="Tipo de evento",
        title="Cantidad de eventos por tipo",
        text_auto=True,
    )
    fig_tipo.update_layout(showlegend=False, xaxis_title="", yaxis_title="Número de registros")
    st.plotly_chart(fig_tipo, use_container_width=True)

with g2:
    fig_hist = px.histogram(
        filtrado,
        x="Magnitude",
        nbins=30,
        marginal="box",
        title="Distribución de las magnitudes",
        labels={"Magnitude": "Magnitud", "count": "Frecuencia"},
    )
    st.plotly_chart(fig_hist, use_container_width=True)

g3, g4 = st.columns(2)

with g3:
    fig_scatter = px.scatter(
        filtrado.dropna(subset=["Depth", "Magnitude"]),
        x="Depth",
        y="Magnitude",
        color="Type",
        opacity=0.55,
        title="Relación entre profundidad y magnitud",
        labels={"Depth": "Profundidad (km)", "Magnitude": "Magnitud", "Type": "Tipo de evento"},
        hover_data=["Date", "Status"],
    )
    st.plotly_chart(fig_scatter, use_container_width=True)

with g4:
    anual = (
        filtrado.groupby("Year", as_index=False)
        .size()
        .rename(columns={"size": "Cantidad de eventos"})
    )
    fig_anual = px.line(
        anual,
        x="Year",
        y="Cantidad de eventos",
        markers=True,
        title="Evolución anual de los registros",
        labels={"Year": "Año", "Cantidad de eventos": "Número de registros"},
    )
    st.plotly_chart(fig_anual, use_container_width=True)

fig_violin = px.violin(
    filtrado.dropna(subset=["Depth_Category", "Magnitude"]),
    x="Depth_Category",
    y="Magnitude",
    color="Depth_Category",
    box=True,
    points=False,
    title="Distribución de la magnitud según categoría de profundidad",
    labels={"Depth_Category": "Categoría de profundidad", "Magnitude": "Magnitud"},
)
fig_violin.update_layout(showlegend=False)
st.plotly_chart(fig_violin, use_container_width=True)

# ---------------------------------------------------------------------
# Prueba estadística: Welch para Reviewed vs Automatic
# ---------------------------------------------------------------------
st.subheader("🧪 Comparación estadística según el estado del registro")

st.markdown(
    """
    Se aplica una **prueba t de Welch** para comparar el promedio de magnitud
    entre los registros clasificados como *Reviewed* y *Automatic*. Esta prueba
    no exige asumir que ambos grupos tienen la misma varianza. La prueba se
    calcula con los filtros actualmente seleccionados; si uno de los grupos
    no tiene suficientes observaciones, se informa que no es posible calcularla.
    """
)

grupo_reviewed = filtrado.loc[filtrado["Status"] == "Reviewed", "Magnitude"].dropna()
grupo_automatic = filtrado.loc[filtrado["Status"] == "Automatic", "Magnitude"].dropna()

if len(grupo_reviewed) >= 2 and len(grupo_automatic) >= 2:
    resultado = ttest_ind(grupo_reviewed, grupo_automatic, equal_var=False)
    diferencia = grupo_reviewed.mean() - grupo_automatic.mean()

    t1, t2, t3 = st.columns(3)
    t1.metric("Promedio Reviewed", f"{grupo_reviewed.mean():.3f}", f"n = {len(grupo_reviewed):,}")
    t2.metric("Promedio Automatic", f"{grupo_automatic.mean():.3f}", f"n = {len(grupo_automatic):,}")
    t3.metric("Diferencia de promedios", f"{diferencia:.3f}")

    st.write(f"**Estadístico t:** {resultado.statistic:.4f}")
    st.write(f"**Valor p:** {resultado.pvalue:.4e}")
    alpha = 0.05
    if resultado.pvalue < alpha:
        st.success(
            "Con un nivel de significancia de 0,05, se encuentra evidencia "
            "estadística de una diferencia entre los promedios de magnitud "
            "de los dos grupos en los registros filtrados."
        )
    else:
        st.info(
            "Con un nivel de significancia de 0,05, no se encuentra evidencia "
            "estadística suficiente para afirmar que los promedios sean diferentes."
        )
    st.caption(
        "La significancia estadística no demuestra causalidad. La interpretación "
        "también debe considerar el tamaño de los grupos, los filtros aplicados "
        "y las características del proceso de revisión de los registros."
    )
else:
    st.info(
        "Para realizar la prueba t de Welch se necesitan al menos dos registros "
        "en cada grupo (Reviewed y Automatic). Ajusta los filtros."
    )

# ---------------------------------------------------------------------
# Narrativa e interpretación para el público general
# ---------------------------------------------------------------------
st.subheader("📝 Hallazgos e interpretación para el público general")

tipo_principal = filtrado["Type"].value_counts().idxmax()
cantidad_tipo_principal = int(filtrado["Type"].value_counts().max())
porcentaje_tipo = cantidad_tipo_principal / len(filtrado) * 100
anio_con_mas = int(filtrado["Year"].value_counts().idxmax())
cantidad_anio = int(filtrado["Year"].value_counts().max())
mediana_mag = filtrado["Magnitude"].median()
mediana_depth = filtrado["Depth"].median()

# Correlación calculada con los registros que tienen ambas variables disponibles.
datos_correlacion = filtrado[["Depth", "Magnitude"]].dropna()
correlacion = datos_correlacion["Depth"].corr(datos_correlacion["Magnitude"])

# Interpretación automática del coeficiente de correlación.
if pd.isna(correlacion):
    texto_correlacion = (
        "no se pudo calcular con los registros seleccionados, porque no hay "
        "suficientes datos válidos o una de las variables no presenta variación"
    )
else:
    fuerza = abs(correlacion)
    if fuerza < 0.10:
        nivel_correlacion = "muy débil"
    elif fuerza < 0.30:
        nivel_correlacion = "débil"
    elif fuerza < 0.50:
        nivel_correlacion = "moderada"
    elif fuerza < 0.70:
        nivel_correlacion = "considerable"
    else:
        nivel_correlacion = "fuerte"

    if correlacion > 0:
        direccion = "positiva"
    elif correlacion < 0:
        direccion = "negativa"
    else:
        direccion = "nula"

    texto_correlacion = (
        f"**{correlacion:.3f}**, lo que indica una relación lineal "
        f"{nivel_correlacion} y {direccion} entre estas dos variables"
    )

# Traducción de las categorías originales para facilitar su lectura.
nombres_tipo = {
    "Earthquake": "Terremoto (Earthquake)",
    "Nuclear Explosion": "Explosión nuclear (Nuclear Explosion)",
    "Explosion": "Explosión (Explosion)",
    "Rock Burst": "Estallido de roca (Rock Burst)",
}
tipo_principal_texto = nombres_tipo.get(tipo_principal, str(tipo_principal))

texto_interpretacion = f"""
### ¿Qué analicé?

Analicé el conjunto de datos **Significant Earthquakes 1965–2016**, que reúne
registros de eventos sísmicos recopilados por el Servicio Geológico de
Estados Unidos (USGS) y distribuidos mediante Kaggle. Para esta selección
se consideran **{len(filtrado):,} registros**, correspondientes al período
comprendido entre **{rango_anios[0]} y {rango_anios[1]}**. Se examinan variables
como el tipo de evento, el año, la magnitud y la profundidad. Los filtros
laterales permiten seleccionar diferentes registros y actualizar los
resultados del análisis.

### ¿Qué encontré?

La magnitud promedio de los eventos seleccionados es
**{filtrado['Magnitude'].mean():.2f}**, mientras que la mediana es
**{mediana_mag:.2f}**. La desviación estándar de la magnitud es
**{filtrado['Magnitude'].std():.3f}**, una medida que permite conocer cuánto
varían los valores alrededor del promedio. Por su parte, la profundidad
promedio es de **{filtrado['Depth'].mean():.2f} km** y la mediana es de
**{mediana_depth:.2f} km**.

El tipo de evento más frecuente es **{tipo_principal_texto}**, con
**{cantidad_tipo_principal:,} registros ({porcentaje_tipo:.2f} %)**. El año
con mayor cantidad de registros dentro de la selección es **{anio_con_mas}**,
con **{cantidad_anio:,} eventos**.

La correlación de Pearson entre profundidad y magnitud es {texto_correlacion}.
Este resultado se calcula con los registros seleccionados que tienen datos
disponibles para ambas variables. El histograma permite observar cómo se
distribuyen las magnitudes; el gráfico de dispersión muestra la relación
entre profundidad y magnitud, y el gráfico anual permite explorar la
cantidad de registros a través del tiempo.

### ¿Qué significa?

Estos resultados describen los eventos incluidos en el catálogo y los
filtros seleccionados. Que un año tenga más registros no significa
necesariamente que durante ese período haya ocurrido una mayor actividad
sísmica real. También pueden influir la cobertura de las estaciones de
medición, los criterios de inclusión y los procedimientos utilizados para
registrar los eventos.

La correlación permite identificar si dos variables tienden a variar
conjuntamente, pero no demuestra que una sea la causa de la otra. Asimismo,
la comparación estadística entre los registros *Reviewed* (revisados) y
*Automatic* (automáticos), presentada anteriormente, permite evaluar si
existen diferencias entre sus magnitudes promedio, sin demostrar una
relación de causa y efecto.

### ¿Qué recomendaría?

Recomiendo consultar conjuntamente los gráficos y las métricas, modificar
los filtros de tipo, período, magnitud, profundidad y estado, y comparar
cómo cambian los resultados. Al comunicar un hallazgo, es importante
mencionar el período y los filtros utilizados, en lugar de presentar una
cifra aislada.

Este catálogo permite explorar patrones históricos de los eventos sísmicos,
pero no debe utilizarse por sí solo para predecir terremotos ni determinar
el riesgo de una comunidad. Una evaluación del riesgo sísmico requiere
información adicional sobre la ubicación, las condiciones geológicas, la
población expuesta, la vulnerabilidad de las construcciones y los daños
observados.
"""
st.markdown(texto_interpretacion)

# ---------------------------------------------------------------------
# Tabla y descarga
# ---------------------------------------------------------------------
with st.expander("🔍 Consultar registros filtrados"):
    columnas_mostrar = [
        "Date", "Time", "Type", "Latitude", "Longitude",
        "Depth", "Magnitude", "Magnitude Type", "Status"
    ]
    st.dataframe(
        filtrado[columnas_mostrar].sort_values("Date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )

    csv_descarga = filtrado.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Descargar datos filtrados (CSV)",
        data=csv_descarga,
        file_name="terremotos_filtrados.csv",
        mime="text/csv",
    )

st.divider()
st.caption(
    "Proyecto académico — Tarea 4 | Programación para el Análisis de Datos | UNAD. "
    "Fuente del conjunto de datos: Significant Earthquakes 1965–2016 (USGS/Kaggle)."
)

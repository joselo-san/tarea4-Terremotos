# 🌎 Análisis interactivo de terremotos significativos (1965–2016)

Proyecto académico correspondiente a la **Tarea 4** del curso **Programación para el Análisis de Datos** de la **Universidad Nacional Abierta y a Distancia (UNAD)**.

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo desarrollado con Python y Streamlit para explorar el conjunto de datos *Significant Earthquakes 1965–2016*. El dataset contiene registros de eventos sísmicos asociados al Servicio Geológico de Estados Unidos (USGS) y distribuidos mediante Kaggle. El análisis permite examinar características como el tipo de evento, la fecha, la magnitud y la profundidad.

La aplicación facilita la exploración de los datos mediante filtros y visualizaciones interactivas. Se seleccionó este conjunto de datos porque permite estudiar patrones históricos, comparar características de los eventos y aplicar técnicas de análisis exploratorio y validación estadística. Los resultados describen los registros disponibles y no constituyen, por sí solos, una estimación del riesgo sísmico ni permiten predecir terremotos.

## Dashboard publicado

[**Abrir el dashboard en Streamlit Community Cloud**](https://tarea4-terremotos.streamlit.app/)

## Captura del dashboard

![Captura del dashboard de terremotos](capturas/dashboard-terremotos.png)

## Funcionalidades principales

- Filtros interactivos por tipo de evento, periodo, magnitud, profundidad y estado del registro.
- Indicadores dinámicos: cantidad de eventos, magnitud promedio, desviación estándar, profundidad promedio y magnitud máxima.
- Cinco visualizaciones interactivas: eventos por tipo, distribución de magnitudes, relación entre profundidad y magnitud, evolución anual y magnitud según categoría de profundidad.
- Prueba t de Welch para comparar la magnitud promedio de los registros `Reviewed` y `Automatic`.
- Interpretación narrativa que se actualiza según los filtros seleccionados.
- Tabla de registros filtrados y descarga de datos en formato CSV.

## Hallazgos principales del análisis exploratorio

- El conjunto de datos contiene **23.412 registros** y **21 variables**.
- La categoría `Earthquake` es la más frecuente, con **23.232 registros** (aproximadamente **99,23 %** del conjunto).
- La magnitud promedio general es aproximadamente **5,88**, con una desviación estándar cercana a **0,423**.
- Se encontró una correlación positiva alta (**r ≈ 0,813**) entre `Depth Seismic Stations` y `Magnitude Seismic Stations`, calculada con **636 registros** que tenían información disponible en ambas variables. Esta asociación no demuestra causalidad.
- La prueba t de Welch encontró una diferencia estadísticamente significativa entre las magnitudes promedio de los registros `Reviewed` (≈ **5,867**) y `Automatic` (≈ **6,006**) (t ≈ **-15,275**; p ≈ **6,21 × 10⁻⁵¹**). Este resultado no implica causalidad.

## Estructura del repositorio

```text
tarea4-Terremotos/
├── app.py
├── Terremotos_significativos_1965-2016.csv
├── requirements.txt
├── README.md
└── capturas/
    └── dashboard-terremotos.png
```

## Requisitos

- Python 3.10 o superior.
- pip para instalar las dependencias.

## Instalación y ejecución local

1. Clonar el repositorio:

   ```bash
   git clone https://github.com/joselo-san/tarea4-Terremotos.git
   ```

2. Entrar en la carpeta del proyecto:

   ```bash
   cd tarea4-Terremotos
   ```

3. (Opcional, recomendado) Crear y activar un entorno virtual.

   En Windows:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

   En macOS o Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Instalar las librerías:

   ```bash
   pip install -r requirements.txt
   ```

5. Ejecutar el dashboard:

   ```bash
   streamlit run app.py
   ```

6. Abrir en el navegador la dirección local que indique Streamlit, normalmente `http://localhost:8501`.

## Tecnologías utilizadas

- **Python:** lenguaje de programación.
- **Streamlit:** desarrollo de la aplicación web interactiva.
- **Pandas y NumPy:** preparación y análisis de los datos.
- **Plotly:** visualizaciones interactivas.
- **SciPy:** prueba estadística t de Welch.

## Fuente de los datos

- [Significant Earthquakes 1965–2016 — Kaggle](https://www.kaggle.com/datasets/usgs/earthquake-database)
- Servicio Geológico de Estados Unidos (USGS).

## Alcance y limitaciones

Los resultados dependen de los registros disponibles y de los filtros aplicados. La cantidad de registros por año no representa necesariamente la cantidad real de terremotos ocurridos, pues puede estar influida por la cobertura de medición y los criterios de registro. Las correlaciones y diferencias estadísticas no demuestran causalidad. Para evaluar el riesgo sísmico se requiere información adicional sobre condiciones geológicas, exposición, vulnerabilidad y daños.

## Información académica

- **Estudiante:** José Luis Puerto Caro
- **Curso:** Programación para el Análisis de Datos
- **Institución:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Actividad:** Tarea 4 - Comunicación de resultados mediante dashboard interactivo
- **Fecha:** 9 de diciembre de 2026

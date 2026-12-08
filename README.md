# Dashboard de terremotos significativos (1965–2016)

Proyecto académico de la Tarea 4 del curso **Programación para el Análisis de Datos** de la UNAD.

## Descripción

Aplicación interactiva desarrollada con Streamlit para explorar el conjunto de datos *Significant Earthquakes 1965–2016*, asociado al Servicio Geológico de Estados Unidos (USGS) y distribuido mediante Kaggle.

El dashboard incluye:

- Filtros por tipo de evento, periodo, magnitud, profundidad y estado del registro.
- Indicadores de cantidad de eventos, magnitud promedio, profundidad promedio y magnitud máxima.
- Gráficos interactivos de distribución por tipo, magnitud, relación profundidad-magnitud, evolución anual y magnitud por categoría de profundidad.
- Prueba t de Welch para comparar magnitudes entre registros `Reviewed` y `Automatic`.
- Interpretación narrativa que se actualiza con los filtros.
- Tabla de registros y descarga de los datos filtrados.

## Archivos

```text
dashboard-terremotos/
├── app.py
├── Terremotos_significativos_1965-2016.csv
├── requirements.txt
└── README.md
```

## Ejecución local

1. Instalar Python 3.10 o superior.
2. Abrir una terminal en la carpeta del proyecto.
3. Instalar dependencias:

   ```bash
   pip install -r requirements.txt
   ```

4. Ejecutar la aplicación:

   ```bash
   streamlit run app.py
   ```

5. Abrir en el navegador la dirección local que muestra Streamlit (normalmente `http://localhost:8501`).

## Publicación en Streamlit Community Cloud

1. Crear un repositorio público en GitHub.
2. Subir `app.py`, el archivo CSV, `requirements.txt` y `README.md` a la raíz del repositorio.
3. Ingresar a https://share.streamlit.io/ e iniciar sesión con GitHub.
4. Seleccionar **Create app** y elegir el repositorio, la rama y el archivo principal `app.py`.
5. Seleccionar **Deploy** y esperar a que finalice la instalación de dependencias.

## Fuente y alcance

Dataset: [Significant Earthquakes 1965–2016 — Kaggle](https://www.kaggle.com/datasets/usgs/earthquake-database).

Los resultados describen únicamente los registros del archivo. No constituyen una estimación directa del riesgo sísmico ni permiten establecer relaciones causales.

## Nota estadística

La prueba t de Welch se recalcula con los registros que permanecen después de aplicar los filtros. Se utiliza un nivel de significancia de 0,05. La interpretación debe considerar el tamaño de los grupos y el alcance de los datos.

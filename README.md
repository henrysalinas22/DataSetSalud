---
title: DataSetSalud
sdk: docker
app_port: 7860
---

# DataSetSalud

Prototipo académico para estimar el riesgo de diabetes a partir de datos clínicos y hábitos. El resultado es orientativo y no reemplaza un diagnóstico profesional.

## Estructura

```text
DataSetSalud/
├── DataSet1.xlsx
├── train.py
├── requirements.txt
├── resultados_metricas.md       # generado al entrenar
├── models/
│   └── diabetes_model.joblib   # generado al entrenar
├── backend/
│   ├── main.py                 # rutas API y frontend estático
│   ├── schemas.py              # validación Pydantic v2
│   └── services.py             # carga del modelo y predicción
└── frontend/
    ├── index.html
    ├── styles.css
    └── app.js
```

## Requisitos e instalación

Se recomienda Python 3.10 o posterior. Desde la raíz del proyecto, crea y activa un entorno virtual e instala las dependencias:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Entrenamiento y métricas

Coloca el archivo `DataSet1.xlsx` en la raíz y ejecuta:

```powershell
python train.py
```

El entrenamiento mantiene las columnas definidas en el script y separa los datos de forma estratificada (80% entrenamiento, 20% prueba; semilla 42). Compara Regresión Logística, Random Forest y SVM, además de KNN y Árbol de decisión como referencia, en dos escenarios: sin tratamiento y con SMOTE. SMOTE se aplica dentro del pipeline únicamente a los datos de entrenamiento después del preprocesamiento; el conjunto de prueba no se sobremuestrea.

El script imprime y genera `resultados_metricas.md`, con Accuracy, Precision, Recall, F1-Score, ROC-AUC, PR-AUC y matrices de confusión de cada modelo/tratamiento. El modelo final se elige priorizando Recall, seguido de PR-AUC y F1-Score, y se serializa con su preprocesador en `models/diabetes_model.joblib`.

## API

Después de entrenar el modelo, inicia FastAPI desde la raíz. La misma aplicación sirve el frontend en `/` y la API:

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 7860 --reload
```

- `GET http://127.0.0.1:7860/health`: estado de la API y disponibilidad del archivo del modelo.
- `POST http://127.0.0.1:7860/predict`: recibe `edad`, `imc`, `glucosa_mg_dl`, `presion_sistolica`, `nivel_actividad`, `antecedentes_familiares`, `fumador`, `colesterol_mg_dl` y `horas_sueno`; retorna la clase predicha, el porcentaje estimado y un mensaje.

Ejemplo de cuerpo JSON:

```json
{
  "edad": 45,
  "imc": 27.5,
  "glucosa_mg_dl": 105,
  "presion_sistolica": 120,
  "nivel_actividad": "Moderada",
  "antecedentes_familiares": "No",
  "fumador": "No",
  "colesterol_mg_dl": 190,
  "horas_sueno": 7
}
```

La documentación interactiva de FastAPI queda disponible en `http://127.0.0.1:7860/docs`.

## Docker y Hugging Face Spaces

El `Dockerfile` instala las dependencias, incluye `backend/`, `frontend/` y el modelo serializado, y ejecuta Uvicorn en el puerto `7860`. Para probar la imagen localmente:

```bash
docker build -t datasetsalud .
docker run --rm -p 7860:7860 datasetsalud
```

Abre `http://127.0.0.1:7860`. Para Hugging Face Spaces, crea un Space con SDK **Docker** y publica los archivos del proyecto, incluyendo `models/diabetes_model.joblib`. El encabezado YAML de este README declara el SDK Docker y el puerto 7860.

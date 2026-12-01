from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from backend.schemas import PatientInput, PredictionResponse

MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "diabetes_model.joblib"


@lru_cache(maxsize=1)
def _load_model():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"No se encontró el modelo en {MODEL_PATH}. Ejecuta train.py antes de iniciar predicciones."
        )
    return joblib.load(MODEL_PATH)


def predict_risk(patient: PatientInput) -> PredictionResponse:
    model = _load_model()
    patient_data = pd.DataFrame([patient.model_dump()])
    prediction = int(model.predict(patient_data)[0])
    classes = list(model.classes_)
    positive_class_index = classes.index(1)
    probability = float(model.predict_proba(patient_data)[0][positive_class_index])

    if prediction == 1:
        message = "El modelo estima un riesgo elevado de diabetes. Consulta a un profesional de salud."
    else:
        message = "El modelo estima un riesgo bajo de diabetes. Mantén tus controles de salud."

    return PredictionResponse(
        prediction=prediction,
        probability_percent=round(probability * 100, 2),
        message=message,
    )

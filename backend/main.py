from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from backend.schemas import PatientInput, PredictionResponse
from backend.services import MODEL_PATH, predict_risk

app = FastAPI(title="DataSetSalud API", version="1.0.0")


@app.get("/health")
def health() -> dict[str, bool | str]:
    return {"status": "ok", "model_available": MODEL_PATH.is_file()}


@app.post("/predict", response_model=PredictionResponse)
def predict(patient: PatientInput) -> PredictionResponse:
    try:
        return predict_risk(patient)
    except FileNotFoundError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")

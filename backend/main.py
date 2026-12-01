from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import PatientInput, PredictionResponse
from backend.services import MODEL_PATH, predict_risk

app = FastAPI(title="DataSetSalud API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, bool | str]:
    return {"status": "ok", "model_available": MODEL_PATH.is_file()}


@app.post("/predict", response_model=PredictionResponse)
def predict(patient: PatientInput) -> PredictionResponse:
    try:
        return predict_risk(patient)
    except FileNotFoundError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

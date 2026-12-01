from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class PatientInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    edad: int = Field(ge=0, le=120)
    imc: float = Field(gt=0)
    glucosa_mg_dl: float = Field(gt=0)
    presion_sistolica: float = Field(gt=0)
    nivel_actividad: Literal["Baja", "Moderada", "Alta"]
    antecedentes_familiares: Literal["Si", "No"]
    fumador: Literal["Si", "No"]
    colesterol_mg_dl: float = Field(gt=0)
    horas_sueno: float = Field(gt=0, le=24)


class PredictionResponse(BaseModel):
    prediction: Literal[0, 1]
    probability_percent: float = Field(ge=0, le=100)
    message: str

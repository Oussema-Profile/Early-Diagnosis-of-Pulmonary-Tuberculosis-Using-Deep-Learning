from pydantic import BaseModel
from typing import Dict

class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    probabilities: Dict[str, float]

class PatientCreate(BaseModel):
    name: str
    age: int
    email: str
    gender: str | None = None
    cough: str | None = None
    fever: str | None = None
    night_sweats: str | None = None
    weight_loss: str | None = None
    smoking: str | None = None
    previous_tb: str | None = None
    contact_with_tb_patient: str | None = None
    xray_type: str | None = None
    scan_date: str | None = None
    result: str
    confidence: float
    image_path: str

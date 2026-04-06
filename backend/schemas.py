from pydantic import BaseModel
from typing import Dict, Optional


class PredictionResponse(BaseModel):
    prediction: str
    confidence: float
    probabilities: Dict[str, float]


class PatientCreate(BaseModel):
    name: str
    age: int
    email: str
    gender: Optional[str] = None
    cough: Optional[str] = None
    fever: Optional[str] = None
    night_sweats: Optional[str] = None
    weight_loss: Optional[str] = None
    smoking: Optional[str] = None
    previous_tb: Optional[str] = None
    contact_with_tb_patient: Optional[str] = None
    xray_type: Optional[str] = None
    scan_date: Optional[str] = None
    result: str
    confidence: float
    image_path: str
    doctor_id: Optional[int] = None
    patient_user_id: Optional[int] = None
    appointment_datetime: Optional[str] = None


class UserSignup(BaseModel):
    name: str
    email: str
    password: str
    role: str


class UserLogin(BaseModel):
    email: str
    password: str
    role: str

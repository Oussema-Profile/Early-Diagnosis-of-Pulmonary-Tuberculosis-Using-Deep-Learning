from pydantic import BaseModel
from typing import Dict

class PredictionResponse(BaseModel):
    prediction: str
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
    scheduled_visit: str | None = None
    scheduled_visit_time: str | None = None
    result: str
    image_path: str


class PatientScheduledVisitUpdate(BaseModel):
    scheduled_visit: str | None = None
    scheduled_visit_time: str | None = None


class FirstTimePatientCreate(BaseModel):
    name: str
    age: int
    email: str
    phone: str | None = None
    address: str | None = None
    gender: str | None = None
    visit_reason: str | None = None
    planned_visit: str | None = None
    planned_visit_time: str | None = None
    notes: str | None = None


class FirstTimePatientUpdate(FirstTimePatientCreate):
    status: str | None = None
    converted_patient_id: int | None = None


class FirstTimePatientPlannedVisitUpdate(BaseModel):
    planned_visit: str | None = None
    planned_visit_time: str | None = None

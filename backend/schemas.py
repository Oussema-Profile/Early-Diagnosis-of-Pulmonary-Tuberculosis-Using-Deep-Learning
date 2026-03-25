from pydantic import BaseModel

class PatientCreate(BaseModel):
    name: str
    age: int
    email: str
    result: str
    confidence: float

class PatientResponse(PatientCreate):
    id: int

    class Config:
        from_attributes = True
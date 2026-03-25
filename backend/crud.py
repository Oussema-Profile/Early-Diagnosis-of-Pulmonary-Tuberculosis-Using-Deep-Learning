from sqlalchemy.orm import Session
import  models, schemas 

def create_patient(db: Session, patient: schemas.PatientCreate):
    db_patient = models.Patient(**patient.dict())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

def get_patients(db: Session):
    return db.query(models.Patient).all()

def delete_patient(db: Session, patient_id: int):
    patient = db.query(models.Patient).get(patient_id)
    if patient:
        db.delete(patient)
        db.commit()
from sqlalchemy.orm import Session

try:
    from . import models, schemas
except ImportError:
    import models
    import schemas

def create_patient(db: Session, patient: schemas.PatientCreate):
    db_patient = models.Patient(**patient.dict())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient

def get_patients(db: Session):
    return db.query(models.Patient).order_by(models.Patient.id.desc()).all()


def get_all_patients(db: Session):
    return db.query(models.Patient).all()

def get_patient_by_id(db: Session, patient_id: int):
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()

def delete_patient(db: Session, patient_id: int):
    patient = get_patient_by_id(db, patient_id)
    if patient:
        db.delete(patient)
        db.commit()


def create_first_time_patient(db: Session, patient: schemas.FirstTimePatientCreate):
    db_patient = models.FirstTimePatient(**patient.dict(), status="Waiting for X-ray")
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient


def get_first_time_patients(db: Session):
    return db.query(models.FirstTimePatient).order_by(models.FirstTimePatient.id.desc()).all()


def get_all_first_time_patients(db: Session):
    return db.query(models.FirstTimePatient).all()


def get_first_time_patient_by_id(db: Session, patient_id: int):
    return db.query(models.FirstTimePatient).filter(models.FirstTimePatient.id == patient_id).first()


def delete_first_time_patient(db: Session, patient_id: int):
    patient = get_first_time_patient_by_id(db, patient_id)
    if patient:
        db.delete(patient)
        db.commit()

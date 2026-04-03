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

def get_patient_by_id(db: Session, patient_id: int):
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()

def delete_patient(db: Session, patient_id: int):
    patient = get_patient_by_id(db, patient_id)
    if patient:
        db.delete(patient)
        db.commit()


def get_health_content(db: Session):
    return (
        db.query(models.HealthContent)
        .order_by(models.HealthContent.section, models.HealthContent.display_order)
        .all()
    )


def seed_health_content(db: Session):
    if db.query(models.HealthContent).first():
        return

    rows = [
        models.HealthContent(
            section="what_is_tb",
            title="What is Tuberculosis?",
            body="Tuberculosis is an infectious disease caused by Mycobacterium tuberculosis that mainly affects the lungs and can become severe without early care.",
            icon="stethoscope",
            display_order=1,
        ),
        models.HealthContent(
            section="what_is_tb",
            title="How it spreads",
            body="Tuberculosis spreads through the air when an infected person coughs, sneezes, speaks, or sings, especially in poorly ventilated spaces.",
            icon="wind",
            display_order=2,
        ),
        models.HealthContent(
            section="symptoms",
            title="Persistent cough",
            body="A cough lasting more than two weeks should be medically evaluated.",
            icon="lungs",
            display_order=1,
        ),
        models.HealthContent(
            section="symptoms",
            title="Fever",
            body="Low-grade or ongoing fever may accompany active infection.",
            icon="thermometer",
            display_order=2,
        ),
        models.HealthContent(
            section="symptoms",
            title="Night sweats",
            body="Night sweats are a common constitutional symptom in TB.",
            icon="moon",
            display_order=3,
        ),
        models.HealthContent(
            section="symptoms",
            title="Weight loss",
            body="Unexplained weight loss can be a warning sign.",
            icon="scale",
            display_order=4,
        ),
        models.HealthContent(
            section="symptoms",
            title="Chest pain",
            body="Chest discomfort may appear when lung tissue is affected.",
            icon="heart-pulse",
            display_order=5,
        ),
        models.HealthContent(
            section="symptoms",
            title="Fatigue",
            body="Persistent tiredness can be associated with chronic infection.",
            icon="battery-low",
            display_order=6,
        ),
        models.HealthContent(
            section="risk_factors",
            title="HIV",
            body="HIV infection increases the risk of progression from latent to active TB.",
            icon="shield-alert",
            display_order=1,
        ),
        models.HealthContent(
            section="risk_factors",
            title="Smoking",
            body="Smoking damages the lungs and raises the risk of pulmonary disease.",
            icon="cigarette",
            display_order=2,
        ),
        models.HealthContent(
            section="risk_factors",
            title="Close contact",
            body="Living or working closely with someone who has active TB increases exposure risk.",
            icon="users",
            display_order=3,
        ),
        models.HealthContent(
            section="risk_factors",
            title="Malnutrition",
            body="Poor nutrition weakens the immune response.",
            icon="apple",
            display_order=4,
        ),
        models.HealthContent(
            section="risk_factors",
            title="Weak immune system",
            body="Immunosuppression increases susceptibility to TB infection and disease.",
            icon="shield",
            display_order=5,
        ),
        models.HealthContent(
            section="risk_factors",
            title="Crowded environments",
            body="Overcrowded places make airborne transmission more likely.",
            icon="building",
            display_order=6,
        ),
        models.HealthContent(
            section="detection_steps",
            title="Upload chest X-ray",
            body="A clinician uploads the patient chest X-ray to the system.",
            icon="upload",
            display_order=1,
        ),
        models.HealthContent(
            section="detection_steps",
            title="AI analysis",
            body="The model analyzes radiographic patterns associated with tuberculosis and related abnormalities.",
            icon="brain",
            display_order=2,
        ),
        models.HealthContent(
            section="detection_steps",
            title="Result with confidence",
            body="The system returns a class prediction with confidence to support clinical review.",
            icon="chart",
            display_order=3,
        ),
        models.HealthContent(
            section="footer",
            title="Disclaimer",
            body="This system assists diagnosis but does not replace professional medical judgment.",
            icon="alert",
            display_order=1,
        ),
    ]

    db.add_all(rows)
    db.commit()

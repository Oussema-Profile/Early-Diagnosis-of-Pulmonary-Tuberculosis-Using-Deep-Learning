import hashlib
from sqlalchemy.orm import Session

try:
    from . import models, schemas
except ImportError:
    import models
    import schemas


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def create_patient(db: Session, patient: schemas.PatientCreate):
    db_patient = models.Patient(**patient.dict())
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return db_patient


def get_patients(db: Session, doctor_id: int | None = None, patient_user_id: int | None = None):
    query = db.query(models.Patient)

    if doctor_id:
        query = query.filter(models.Patient.doctor_id == doctor_id)

    if patient_user_id:
        query = query.filter(models.Patient.patient_user_id == patient_user_id)

    return query.order_by(models.Patient.id.desc()).all()


def get_patient_by_id(db: Session, patient_id: int):
    return db.query(models.Patient).filter(models.Patient.id == patient_id).first()


def delete_patient(db: Session, patient_id: int):
    patient = get_patient_by_id(db, patient_id)
    if patient:
        db.delete(patient)
        db.commit()


def create_user(db: Session, payload: schemas.UserSignup):
    db_user = models.User(
        name=payload.name,
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        role=payload.role,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email.lower()).first()


def authenticate_user(db: Session, payload: schemas.UserLogin):
    user = get_user_by_email(db, payload.email)
    if not user:
        return None
    if user.role != payload.role:
        return None
    if user.password_hash != hash_password(payload.password):
        return None
    return user


def get_doctors(db: Session):
    return db.query(models.User).filter(models.User.role == "doctor").order_by(models.User.name).all()


def get_health_content(db: Session):
    return (
        db.query(models.HealthContent)
        .order_by(models.HealthContent.section, models.HealthContent.display_order)
        .all()
    )


def seed_doctors(db: Session):
    doctors = [
        {
            "name": "Dr. Slim Ben Youssef",
            "email": "slim.doctor@tbcare.local",
            "password": "doctor123",
            "specialty": "Pulmonologist / TB management",
            "location": "Tunis",
            "availability": "Mon-Wed 09:00-14:00",
            "languages": "Arabic, French, English",
            "description": "Focuses on respiratory TB confirmation, treatment planning, and urgent lung cases.",
        },
        {
            "name": "Dr. Leila Mansour",
            "email": "leila.doctor@tbcare.local",
            "password": "doctor123",
            "specialty": "Radiology and chest imaging",
            "location": "Sousse",
            "availability": "Tue-Thu 10:00-16:00",
            "languages": "Arabic, French",
            "description": "Reviews chest X-rays and validates imaging-supported TB screening results.",
        },
        {
            "name": "Dr. Hatem Gharbi",
            "email": "hatem.doctor@tbcare.local",
            "password": "doctor123",
            "specialty": "Infectious diseases",
            "location": "Sfax",
            "availability": "Daily 08:30-12:30",
            "languages": "Arabic, English",
            "description": "Handles infectious high-risk cases, complex follow-up, and escalation pathways.",
        },
    ]

    for item in doctors:
        existing = get_user_by_email(db, item["email"])
        if existing:
            continue

        db.add(
            models.User(
                name=item["name"],
                email=item["email"],
                password_hash=hash_password(item["password"]),
                role="doctor",
                specialty=item["specialty"],
                location=item["location"],
                availability=item["availability"],
                languages=item["languages"],
                description=item["description"],
            )
        )

    db.commit()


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
            section="risk_factors",
            title="Smoking",
            body="Smoking damages the lungs and raises the risk of pulmonary disease.",
            icon="cigarette",
            display_order=1,
        ),
        models.HealthContent(
            section="risk_factors",
            title="Close contact",
            body="Living or working closely with someone who has active TB increases exposure risk.",
            icon="users",
            display_order=2,
        ),
        models.HealthContent(
            section="risk_factors",
            title="Weak immune system",
            body="Immunosuppression increases susceptibility to TB infection and disease.",
            icon="shield",
            display_order=3,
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

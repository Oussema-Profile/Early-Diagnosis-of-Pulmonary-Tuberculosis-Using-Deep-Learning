from fastapi import FastAPI, UploadFile, File, Depends, Form, HTTPException, Request
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import shutil
import uuid

try:
    from . import crud, models, schemas
    from .database import SessionLocal, engine, ensure_patient_schema
    from .ml_model import predict_image
except ImportError:
    import crud
    import models
    import schemas
    from database import SessionLocal, engine, ensure_patient_schema
    from ml_model import predict_image

models.Base.metadata.create_all(bind=engine)
ensure_patient_schema()
db_for_seed = SessionLocal()
try:
    crud.seed_doctors(db_for_seed)
    crud.seed_health_content(db_for_seed)
finally:
    db_for_seed.close()

app = FastAPI()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)
UPLOAD_DIR = os.path.join(PROJECT_ROOT, "uploads")
LEGACY_UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def build_image_url(request: Request, image_path: str | None):
    if not image_path:
        return None
    filename = os.path.basename(image_path.replace("\\", "/"))
    return str(request.url_for("uploads", path=filename))


def delete_image_file(image_path: str | None):
    if not image_path:
        return

    normalized_path = image_path.replace("\\", "/")
    filename = os.path.basename(normalized_path)
    candidate_paths = []

    if os.path.isabs(image_path):
        candidate_paths.append(image_path)
    else:
        candidate_paths.extend(
            [
                os.path.join(PROJECT_ROOT, normalized_path.replace("/", os.sep)),
                os.path.join(BASE_DIR, normalized_path.replace("/", os.sep)),
                os.path.join(UPLOAD_DIR, filename),
                os.path.join(LEGACY_UPLOAD_DIR, filename),
            ]
        )

    for candidate_path in dict.fromkeys(candidate_paths):
        if os.path.exists(candidate_path):
            os.remove(candidate_path)


def serialize_user(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "specialty": user.specialty,
        "location": user.location,
        "availability": user.availability,
        "languages": user.languages,
        "description": user.description,
    }


def serialize_patient(patient, request: Request):
    return {
        "id": patient.id,
        "name": patient.name,
        "age": patient.age,
        "email": patient.email,
        "gender": patient.gender,
        "cough": patient.cough,
        "fever": patient.fever,
        "night_sweats": patient.night_sweats,
        "weight_loss": patient.weight_loss,
        "smoking": patient.smoking,
        "previous_tb": patient.previous_tb,
        "contact_with_tb_patient": patient.contact_with_tb_patient,
        "xray_type": patient.xray_type,
        "scan_date": patient.scan_date,
        "result": patient.result,
        "confidence": patient.confidence,
        "image_path": patient.image_path,
        "image_url": build_image_url(request, patient.image_path),
        "doctor_id": patient.doctor_id,
        "patient_user_id": patient.patient_user_id,
        "appointment_datetime": patient.appointment_datetime,
        "doctor": serialize_user(patient.doctor) if patient.doctor else None,
    }


@app.post("/auth/signup")
def signup(payload: schemas.UserSignup, db: Session = Depends(get_db)):
    if payload.role not in {"patient"}:
        raise HTTPException(status_code=400, detail="Only patient signup is allowed here")

    existing = crud.get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    user = crud.create_user(db, payload)
    return serialize_user(user)


@app.post("/auth/login")
def login(payload: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, payload)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return serialize_user(user)


@app.get("/doctors")
def get_doctors(db: Session = Depends(get_db)):
    return [serialize_user(doctor) for doctor in crud.get_doctors(db)]


@app.post("/predict")
async def analyze(
    request: Request,
    name: str = Form(...),
    age: int = Form(...),
    email: str = Form(...),
    gender: str = Form(""),
    cough: str = Form("No"),
    fever: str = Form("No"),
    night_sweats: str = Form("No"),
    weight_loss: str = Form("No"),
    smoking: str = Form("No"),
    previous_tb: str = Form("No"),
    contact_with_tb_patient: str = Form("No"),
    xray_type: str = Form(""),
    scan_date: str = Form(""),
    doctor_id: int = Form(...),
    patient_user_id: int = Form(...),
    appointment_datetime: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    use_preprocessing: bool = True,
):
    filename = f"{uuid.uuid4()}_{file.filename}"
    absolute_filepath = os.path.join(UPLOAD_DIR, filename)

    with open(absolute_filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    prediction_data = predict_image(absolute_filepath, use_preprocessing)

    patient = schemas.PatientCreate(
        name=name,
        age=age,
        email=email,
        gender=gender or None,
        cough=cough,
        fever=fever,
        night_sweats=night_sweats,
        weight_loss=weight_loss,
        smoking=smoking,
        previous_tb=previous_tb,
        contact_with_tb_patient=contact_with_tb_patient,
        xray_type=xray_type or None,
        scan_date=scan_date or None,
        result=prediction_data["prediction"],
        confidence=prediction_data["confidence"],
        image_path=f"uploads/{filename}",
        doctor_id=doctor_id,
        patient_user_id=patient_user_id,
        appointment_datetime=appointment_datetime or None,
    )
    db_patient = crud.create_patient(db, patient)
    return serialize_patient(db_patient, request)


@app.get("/patients")
def get_patients(
    request: Request,
    doctor_id: int | None = None,
    patient_user_id: int | None = None,
    db: Session = Depends(get_db),
):
    patients = crud.get_patients(db, doctor_id=doctor_id, patient_user_id=patient_user_id)
    return [serialize_patient(patient, request) for patient in patients]


@app.put("/update/{patient_id}")
async def update_patient(
    request: Request,
    patient_id: int,
    name: str = Form(...),
    age: int = Form(...),
    email: str = Form(...),
    gender: str = Form(""),
    cough: str = Form("No"),
    fever: str = Form("No"),
    night_sweats: str = Form("No"),
    weight_loss: str = Form("No"),
    smoking: str = Form("No"),
    previous_tb: str = Form("No"),
    contact_with_tb_patient: str = Form("No"),
    xray_type: str = Form(""),
    scan_date: str = Form(""),
    doctor_id: int = Form(...),
    patient_user_id: int = Form(...),
    appointment_datetime: str = Form(""),
    file: UploadFile = File(None),
    db: Session = Depends(get_db),
    use_preprocessing: bool = True,
):
    patient = crud.get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    patient.name = name
    patient.age = age
    patient.email = email
    patient.gender = gender or None
    patient.cough = cough
    patient.fever = fever
    patient.night_sweats = night_sweats
    patient.weight_loss = weight_loss
    patient.smoking = smoking
    patient.previous_tb = previous_tb
    patient.contact_with_tb_patient = contact_with_tb_patient
    patient.xray_type = xray_type or None
    patient.scan_date = scan_date or None
    patient.doctor_id = doctor_id
    patient.patient_user_id = patient_user_id
    patient.appointment_datetime = appointment_datetime or None

    if file:
        delete_image_file(patient.image_path)
        filename = f"{uuid.uuid4()}_{file.filename}"
        absolute_filepath = os.path.join(UPLOAD_DIR, filename)

        with open(absolute_filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        prediction_data = predict_image(absolute_filepath, use_preprocessing)
        patient.image_path = f"uploads/{filename}"
        patient.result = prediction_data["prediction"]
        patient.confidence = prediction_data["confidence"]

    db.commit()
    db.refresh(patient)
    return serialize_patient(patient, request)


@app.delete("/patients/{id}")
def delete_patient(id: int, db: Session = Depends(get_db)):
    patient = crud.get_patient_by_id(db, id)
    if patient:
        delete_image_file(patient.image_path)
    crud.delete_patient(db, id)
    return {"message": "deleted"}

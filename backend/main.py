from fastapi import FastAPI, UploadFile, File, Depends, Form, HTTPException, Request
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import shutil
import uuid
from datetime import date, datetime, timedelta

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

app = FastAPI()
APPOINTMENT_GAP_MINUTES = 30
CLINIC_OPEN_MINUTES = 9 * 60
CLINIC_CLOSE_MINUTES = 18 * 60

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
        "scheduled_visit": patient.scheduled_visit,
        "scheduled_visit_time": patient.scheduled_visit_time,
        "result": patient.result,
        "image_path": patient.image_path,
        "image_url": build_image_url(request, patient.image_path),
    }


def serialize_first_time_patient(patient):
    return {
        "id": patient.id,
        "name": patient.name,
        "age": patient.age,
        "email": patient.email,
        "phone": patient.phone,
        "address": patient.address,
        "gender": patient.gender,
        "visit_reason": patient.visit_reason,
        "planned_visit": patient.planned_visit,
        "planned_visit_time": patient.planned_visit_time,
        "notes": patient.notes,
        "status": patient.status,
        "converted_patient_id": patient.converted_patient_id,
    }


def parse_date(value: str | None):
    if not value:
        return None

    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def parse_visit_time(value: str | None):
    if not value:
        return None

    parts = str(value).strip().split(":")
    if len(parts) < 2:
        return None

    try:
        hours = int(parts[0])
        minutes = int(parts[1])
    except ValueError:
        return None

    if not 0 <= hours <= 23 or not 0 <= minutes <= 59:
        return None

    return hours * 60 + minutes


def format_visit_time(minutes: int):
    return f"{minutes // 60:02}:{minutes % 60:02}"


def appointment_conflict_message(conflict_name: str | None, conflict_time: str):
    patient_name = conflict_name or "another patient"
    return (
        f"This appointment is too close to {patient_name} at {conflict_time}. "
        f"Keep at least {APPOINTMENT_GAP_MINUTES} minutes between patients."
    )


def validate_appointment_slot(
    db: Session,
    visit_date: str | None,
    visit_time: str | None,
    current_type: str | None = None,
    current_id: int | None = None,
):
    normalized_date = str(visit_date or "").strip()
    normalized_time = str(visit_time or "").strip()

    if not normalized_date and not normalized_time:
        return None, None

    if not normalized_date or not normalized_time:
        raise HTTPException(status_code=422, detail="Choose both visit date and visit time.")

    parsed_date = parse_date(normalized_date)
    requested_minutes = parse_visit_time(normalized_time)

    if not parsed_date or requested_minutes is None:
        raise HTTPException(status_code=422, detail="Use a valid visit date and time.")

    if not CLINIC_OPEN_MINUTES <= requested_minutes <= CLINIC_CLOSE_MINUTES:
        raise HTTPException(status_code=422, detail="Choose a visit time between 09:00 AM and 06:00 PM.")

    normalized_date = parsed_date.isoformat()
    normalized_time = format_visit_time(requested_minutes)

    for patient in crud.get_all_patients(db):
        if current_type == "returning" and patient.id == current_id:
            continue

        if parse_date(patient.scheduled_visit) != parsed_date:
            continue

        existing_minutes = parse_visit_time(patient.scheduled_visit_time)
        if existing_minutes is None:
            continue

        if abs(requested_minutes - existing_minutes) < APPOINTMENT_GAP_MINUTES:
            raise HTTPException(
                status_code=409,
                detail=appointment_conflict_message(patient.name, format_visit_time(existing_minutes)),
            )

    for patient in crud.get_all_first_time_patients(db):
        if current_type == "first_time" and patient.id == current_id:
            continue

        if not is_pending_first_time_patient(patient) or parse_date(patient.planned_visit) != parsed_date:
            continue

        existing_minutes = parse_visit_time(patient.planned_visit_time)
        if existing_minutes is None:
            continue

        if abs(requested_minutes - existing_minutes) < APPOINTMENT_GAP_MINUTES:
            raise HTTPException(
                status_code=409,
                detail=appointment_conflict_message(patient.name, format_visit_time(existing_minutes)),
            )

    return normalized_date, normalized_time


def diagnosis_category(result: str | None):
    normalized = str(result or "").strip().lower().replace("-", "_").replace(" ", "_")

    if (
        "sick_but_no_tb" in normalized
        or "no_tb" in normalized
        or "non_tb" in normalized
        or "not_tb" in normalized
        or "abnormal" in normalized
    ):
        return {"key": "sick", "label": "Sick, not TB"}

    if "healthy" in normalized or "normal" in normalized or "negative" in normalized:
        return {"key": "healthy", "label": "Healthy"}

    if normalized == "tb" or "tuberculose" in normalized or "tuberculosis" in normalized:
        return {"key": "tb", "label": "Tuberculose"}

    return {"key": "sick", "label": result or "Pending"}


def is_pending_first_time_patient(patient):
    return not patient.converted_patient_id and patient.status != "Analyzed"


def first_time_visit_item(patient):
    return {
        "id": f"first-time-{patient.id}",
        "patient_id": patient.id,
        "type": "first_time",
        "name": patient.name,
        "email": patient.email,
        "age": patient.age,
        "gender": patient.gender,
        "date": patient.planned_visit,
        "time": patient.planned_visit_time,
        "label": "First visit",
    }


def returning_visit_item(patient):
    return {
        "id": f"returning-{patient.id}",
        "patient_id": patient.id,
        "type": "returning",
        "name": patient.name,
        "email": patient.email,
        "age": patient.age,
        "gender": patient.gender,
        "date": patient.scheduled_visit,
        "time": patient.scheduled_visit_time,
        "label": "Next visit",
    }


def activity_item(patient):
    category = diagnosis_category(patient.result)
    return {
        "id": patient.id,
        "name": patient.name,
        "email": patient.email,
        "scan_date": patient.scan_date,
        "result": patient.result,
        "category_key": category["key"],
        "category_label": category["label"],
    }


def build_dashboard_summary(db: Session):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    next_week = today + timedelta(days=7)
    month_start = today.replace(day=1)

    if month_start.month == 1:
        previous_month_start = month_start.replace(year=month_start.year - 1, month=12)
    else:
        previous_month_start = month_start.replace(month=month_start.month - 1)

    previous_week_start = week_start - timedelta(days=7)
    patients = crud.get_all_patients(db)
    first_time_patients = [
        patient for patient in crud.get_all_first_time_patients(db) if is_pending_first_time_patient(patient)
    ]

    patient_scan_dates = [(patient, parse_date(patient.scan_date)) for patient in patients]
    first_time_visit_dates = [(patient, parse_date(patient.planned_visit)) for patient in first_time_patients]

    patients_today = sum(1 for _, scan_date in patient_scan_dates if scan_date == today)
    patients_today += sum(1 for _, visit_date in first_time_visit_dates if visit_date == today)

    last_month_patients = sum(
        1 for _, scan_date in patient_scan_dates if scan_date and previous_month_start <= scan_date < month_start
    )

    analyses_this_week = sum(
        1 for _, scan_date in patient_scan_dates if scan_date and week_start <= scan_date <= today
    )
    last_week_analyses = sum(
        1 for _, scan_date in patient_scan_dates if scan_date and previous_week_start <= scan_date < week_start
    )

    all_returning_visits = [
        returning_visit_item(patient)
        for patient in patients
        if parse_date(patient.scheduled_visit)
    ]
    all_first_time_visits = [
        first_time_visit_item(patient)
        for patient, visit_date in first_time_visit_dates
        if visit_date
    ]
    returning_visits = [
        visit
        for visit in all_returning_visits
        if (visit_date := parse_date(visit["date"])) and today <= visit_date <= next_week
    ]
    first_time_visits = [
        visit
        for visit in all_first_time_visits
        if (visit_date := parse_date(visit["date"])) and today <= visit_date <= next_week
    ]
    upcoming_visits = sorted(
        returning_visits + first_time_visits,
        key=lambda visit: f'{visit["date"] or ""} {visit["time"] or ""}',
    )

    todays_appointments = [visit for visit in upcoming_visits if visit["date"] == today.isoformat()]
    missed_appointments = sorted(
        [
            visit
            for visit in all_returning_visits + all_first_time_visits
            if (visit_date := parse_date(visit["date"])) and visit_date < today
        ],
        key=lambda visit: f'{visit["date"] or ""} {visit["time"] or ""}',
        reverse=True,
    )

    recent_activity = sorted(
        [activity_item(patient) for patient, scan_date in patient_scan_dates if scan_date],
        key=lambda item: item["scan_date"] or "",
        reverse=True,
    )[:5]

    tb_detected = sum(1 for patient in patients if diagnosis_category(patient.result)["key"] == "tb")

    return {
        "generated_at": datetime.utcnow().isoformat(),
        "metrics": {
            "total_patients": len(patients) + len(first_time_patients),
            "patients_today": patients_today,
            "tb_detected": tb_detected,
            "upcoming_visits": len(upcoming_visits),
            "analyses_this_week": analyses_this_week,
            "last_month_patients": last_month_patients,
            "last_week_analyses": last_week_analyses,
        },
        "recent_activity": recent_activity,
        "todays_appointments": todays_appointments,
        "missed_appointments": missed_appointments[:10],
        "upcoming_visits": upcoming_visits[:10],
    }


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
    first_time_patient_id: int | None = Form(None),
    source_patient_id: int | None = Form(None),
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
        scheduled_visit=None,
        scheduled_visit_time=None,
        result=prediction_data["prediction"],
        image_path=f"uploads/{filename}",
    )
    db_patient = crud.create_patient(db, patient)

    if first_time_patient_id:
        first_time_patient = crud.get_first_time_patient_by_id(db, first_time_patient_id)
        if first_time_patient:
            first_time_patient.status = "Analyzed"
            first_time_patient.converted_patient_id = db_patient.id
            db.commit()

    if source_patient_id:
        source_patient = crud.get_patient_by_id(db, source_patient_id)
        if source_patient:
            source_patient.scheduled_visit = None
            source_patient.scheduled_visit_time = None
            db.commit()

    return serialize_patient(db_patient, request)


@app.get("/patients")
def get_patients(request: Request, db: Session = Depends(get_db)):
    patients = crud.get_patients(db)
    return [serialize_patient(patient, request) for patient in patients]


@app.get("/dashboard-summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    return build_dashboard_summary(db)


@app.get("/first-time-patients")
def get_first_time_patients(db: Session = Depends(get_db)):
    patients = crud.get_first_time_patients(db)
    return [serialize_first_time_patient(patient) for patient in patients]


@app.get("/first-time-patients/{patient_id}")
def get_first_time_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = crud.get_first_time_patient_by_id(db, patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail="First-time patient not found")

    return serialize_first_time_patient(patient)


@app.post("/first-time-patients")
def create_first_time_patient(
    payload: schemas.FirstTimePatientCreate,
    db: Session = Depends(get_db),
):
    payload.planned_visit, payload.planned_visit_time = validate_appointment_slot(
        db,
        payload.planned_visit,
        payload.planned_visit_time,
    )
    patient = crud.create_first_time_patient(db, payload)
    return serialize_first_time_patient(patient)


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

    if file:
        delete_image_file(patient.image_path)

        filename = f"{uuid.uuid4()}_{file.filename}"
        absolute_filepath = os.path.join(UPLOAD_DIR, filename)

        with open(absolute_filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        prediction_data = predict_image(absolute_filepath, use_preprocessing)

        patient.image_path = f"uploads/{filename}"
        patient.result = prediction_data["prediction"]

    db.commit()
    db.refresh(patient)

    return serialize_patient(patient, request)


@app.patch("/patients/{patient_id}/scheduled-visit")
def update_scheduled_visit(
    request: Request,
    patient_id: int,
    payload: schemas.PatientScheduledVisitUpdate,
    db: Session = Depends(get_db),
):
    patient = crud.get_patient_by_id(db, patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    patient.scheduled_visit, patient.scheduled_visit_time = validate_appointment_slot(
        db,
        payload.scheduled_visit,
        payload.scheduled_visit_time,
        current_type="returning",
        current_id=patient.id,
    )
    db.commit()
    db.refresh(patient)

    return serialize_patient(patient, request)


@app.patch("/first-time-patients/{patient_id}/planned-visit")
def update_first_time_planned_visit(
    patient_id: int,
    payload: schemas.FirstTimePatientPlannedVisitUpdate,
    db: Session = Depends(get_db),
):
    patient = crud.get_first_time_patient_by_id(db, patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail="First-time patient not found")

    patient.planned_visit, patient.planned_visit_time = validate_appointment_slot(
        db,
        payload.planned_visit,
        payload.planned_visit_time,
        current_type="first_time",
        current_id=patient.id,
    )
    db.commit()
    db.refresh(patient)

    return serialize_first_time_patient(patient)


@app.delete("/patients/{id}")
def delete_patient(id: int, db: Session = Depends(get_db)):
    patient = crud.get_patient_by_id(db, id)

    if patient:
        delete_image_file(patient.image_path)

    crud.delete_patient(db, id)
    return {"message": "deleted"}


@app.delete("/first-time-patients/{id}")
def delete_first_time_patient(id: int, db: Session = Depends(get_db)):
    crud.delete_first_time_patient(db, id)
    return {"message": "deleted"}

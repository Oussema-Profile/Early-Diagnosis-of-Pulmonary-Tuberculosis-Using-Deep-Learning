from fastapi import FastAPI, UploadFile, File, Depends
from sqlalchemy.orm import Session
import shutil
import  models, schemas, crud
from database import SessionLocal, engine
from ml_model import predict_image

models.Base.metadata.create_all(bind=engine) 

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =========================
# Predict + Save
# =========================
@app.post("/predict")
async def analyze(
    name: str,
    age: int,
    email: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    use_preprocessing: bool = False
): 
    print(file.filename, name, age, email)
    # Save image temporarily
    
    
    with open("temp.jpg", "wb") as buffer:
        shutil.copyfileobj(file.file, buffer) 

    # AI prediction
    prediction_data = predict_image("temp.jpg", use_preprocessing)

    result = prediction_data["prediction"]
    confidence = prediction_data["confidence"]
    # Save in DB
    patient = schemas.PatientCreate(
        name=name,
        age=age,
        email=email,
        result=result,
        confidence=confidence
    )
    db_patient = crud.create_patient(db, patient)

    return db_patient
"""""
    saved = crud.create_patient(db, patient)
    return {"result": result, "patient": saved} """
    
    
# =========================
# GET all patients
# =========================
@app.get("/patients")
def get_patients(db: Session = Depends(get_db)):
    return crud.get_patients(db)


# =========================
# DELETE
# =========================
@app.delete("/patients/{id}")
def delete_patient(id: int, db: Session = Depends(get_db)):
    crud.delete_patient(db, id)
    return {"message": "deleted"}


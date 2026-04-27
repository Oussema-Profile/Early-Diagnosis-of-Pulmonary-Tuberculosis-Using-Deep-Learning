from sqlalchemy import Column, Integer, String

try:
    from .database import Base
except ImportError:
    from database import Base

class Patient(Base):
    __tablename__ = "patient"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    email = Column(String)
    gender = Column(String, nullable=True)
    cough = Column(String, nullable=True)
    fever = Column(String, nullable=True)
    night_sweats = Column(String, nullable=True)
    weight_loss = Column(String, nullable=True)
    smoking = Column(String, nullable=True)
    previous_tb = Column(String, nullable=True)
    contact_with_tb_patient = Column(String, nullable=True)
    xray_type = Column(String, nullable=True)
    scan_date = Column(String, nullable=True)
    scheduled_visit = Column(String, nullable=True)
    scheduled_visit_time = Column(String, nullable=True)
    result = Column(String)
    image_path = Column(String, nullable=True)


class FirstTimePatient(Base):
    __tablename__ = "first_time_patient"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    email = Column(String)
    phone = Column(String, nullable=True)
    address = Column(String, nullable=True)
    gender = Column(String, nullable=True)
    visit_reason = Column(String, nullable=True)
    planned_visit = Column(String, nullable=True)
    planned_visit_time = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    status = Column(String, default="Waiting for X-ray")
    converted_patient_id = Column(Integer, nullable=True)

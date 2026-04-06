from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

try:
    from .database import Base
except ImportError:
    from database import Base


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, index=True)
    specialty = Column(String, nullable=True)
    location = Column(String, nullable=True)
    availability = Column(String, nullable=True)
    languages = Column(String, nullable=True)
    description = Column(String, nullable=True)

    assigned_patients = relationship("Patient", back_populates="doctor", foreign_keys="Patient.doctor_id")
    patient_cases = relationship("Patient", back_populates="patient_user", foreign_keys="Patient.patient_user_id")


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
    result = Column(String)
    confidence = Column(Integer)
    image_path = Column(String, nullable=True)
    doctor_id = Column(Integer, ForeignKey("user.id"), nullable=True, index=True)
    patient_user_id = Column(Integer, ForeignKey("user.id"), nullable=True, index=True)
    appointment_datetime = Column(String, nullable=True)

    doctor = relationship("User", foreign_keys=[doctor_id], back_populates="assigned_patients")
    patient_user = relationship("User", foreign_keys=[patient_user_id], back_populates="patient_cases")


class HealthContent(Base):
    __tablename__ = "health_content"

    id = Column(Integer, primary_key=True, index=True)
    section = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    body = Column(String, nullable=True)
    icon = Column(String, nullable=True)
    image_path = Column(String, nullable=True)
    display_order = Column(Integer, nullable=False, default=0)

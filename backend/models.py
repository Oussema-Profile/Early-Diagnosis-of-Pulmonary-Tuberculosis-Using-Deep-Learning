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
    result = Column(String)
    confidence = Column(Integer)
    image_path = Column(String, nullable=True)


class HealthContent(Base):
    __tablename__ = "health_content"

    id = Column(Integer, primary_key=True, index=True)
    section = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    body = Column(String, nullable=True)
    icon = Column(String, nullable=True)
    image_path = Column(String, nullable=True)
    display_order = Column(Integer, nullable=False, default=0)

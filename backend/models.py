from sqlalchemy import Column, Integer, String
from database import Base

class Patient(Base):
    __tablename__ = "patient"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    age = Column(Integer)
    email = Column(String)
    result = Column(String)
    confidence = Column(Integer)
import os

from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "patient.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH.replace(os.sep, '/')}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


def ensure_patient_schema():
    with engine.begin() as connection:
        patient_exists = connection.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='patient'")
        ).first()

        if patient_exists:
            columns = {
                row[1]
                for row in connection.execute(text("PRAGMA table_info(patient)")).fetchall()
            }

            required_columns = {
                "image_path": "VARCHAR",
                "gender": "VARCHAR",
                "cough": "VARCHAR",
                "fever": "VARCHAR",
                "night_sweats": "VARCHAR",
                "weight_loss": "VARCHAR",
                "smoking": "VARCHAR",
                "previous_tb": "VARCHAR",
                "contact_with_tb_patient": "VARCHAR",
                "xray_type": "VARCHAR",
                "scan_date": "VARCHAR",
                "doctor_id": "INTEGER",
                "patient_user_id": "INTEGER",
                "appointment_datetime": "VARCHAR",
            }

            for column_name, column_type in required_columns.items():
                if column_name not in columns:
                    connection.execute(
                        text(f"ALTER TABLE patient ADD COLUMN {column_name} {column_type}")
                    )

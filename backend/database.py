import os

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "patient.db")
SQLALCHEMY_DATABASE_URL = f"sqlite:///{DB_PATH.replace(os.sep, '/')}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


def ensure_patient_schema():
    with engine.begin() as connection:
        table_exists = connection.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='patient'")
        ).first()

        if not table_exists:
            return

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
            "scheduled_visit": "VARCHAR",
            "scheduled_visit_time": "VARCHAR",
        }

        for column_name, column_type in required_columns.items():
            if column_name not in columns:
                connection.execute(
                    text(f"ALTER TABLE patient ADD COLUMN {column_name} {column_type}")
                )

        first_time_table_exists = connection.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' AND name='first_time_patient'")
        ).first()

        if not first_time_table_exists:
            return

        first_time_columns = {
            row[1]
            for row in connection.execute(text("PRAGMA table_info(first_time_patient)")).fetchall()
        }

        first_time_required_columns = {
            "phone": "VARCHAR",
            "address": "VARCHAR",
            "gender": "VARCHAR",
            "visit_reason": "VARCHAR",
            "planned_visit": "VARCHAR",
            "planned_visit_time": "VARCHAR",
            "notes": "VARCHAR",
            "status": "VARCHAR",
            "converted_patient_id": "INTEGER",
        }

        for column_name, column_type in first_time_required_columns.items():
            if column_name not in first_time_columns:
                connection.execute(
                    text(f"ALTER TABLE first_time_patient ADD COLUMN {column_name} {column_type}")
                )

        obsolete_first_time_columns = [
            "cough",
            "fever",
            "night_sweats",
            "weight_loss",
            "smoking",
            "previous_tb",
            "contact_with_tb_patient",
        ]

        for column_name in obsolete_first_time_columns:
            if column_name in first_time_columns:
                connection.execute(
                    text(f"ALTER TABLE first_time_patient DROP COLUMN {column_name}")
                )

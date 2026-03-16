import os
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

DATABASE_URL = "sqlite:///./emissions.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class EmissionRecord(Base):
    __tablename__ = "emissions"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, index=True)
    electricity_kwh = Column(Float)
    diesel_litre = Column(Float)
    petrol_litre = Column(Float)
    transport_km = Column(Float)
    total_emission = Column(Float)
    predicted_emission = Column(Float)
    anomaly_status = Column(String)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

# Create tables
Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def save_emission_record(db, company_name: str, electricity: float, diesel: float, petrol: float, transport: float, 
                         total_emission: float, predicted_emission: float, anomaly_status: str):
    record = EmissionRecord(
        company_name=company_name,
        electricity_kwh=electricity,
        diesel_litre=diesel,
        petrol_litre=petrol,
        transport_km=transport,
        total_emission=total_emission,
        predicted_emission=predicted_emission,
        anomaly_status=anomaly_status
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def get_emission_history(db, company_name: str):
    return db.query(EmissionRecord).filter(EmissionRecord.company_name == company_name).all()

def get_all_emissions(db):
    return db.query(EmissionRecord).all()

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
import os

from emission_engine import calculate_emissions
from ml_model import predict_emission
from anomaly_detector import detect_anomaly
from recommendation import recommend_actions
from ocr_parser import extract_units
from report_generator import generate_report
from database import get_db, save_emission_record, get_all_emissions, get_emission_history

app = FastAPI(title="Carbon Tracker API")

class EmissionRequest(BaseModel):
    company_name: str
    electricity: float
    diesel: float
    petrol: float
    transport: float

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Carbon Tracker Backend Running"}

@app.post("/calculate-emission")
def calc_emission(request: EmissionRequest, db: Session = Depends(get_db)):
    # Calculate exact emissions
    emissions = calculate_emissions(
        electricity_kwh=request.electricity,
        diesel_litre=request.diesel,
        petrol_litre=request.petrol,
        transport_km=request.transport
    )
    
    # Predict using ML model
    predicted = predict_emission(
        electricity=request.electricity,
        diesel=request.diesel,
        petrol=request.petrol,
        transport=request.transport
    )
    
    # Detect Anomaly
    data_dict = {
        "electricity": request.electricity,
        "diesel": request.diesel,
        "petrol": request.petrol,
        "transport": request.transport
    }
    anomaly_status = detect_anomaly(data_dict)
    
    # Recommendations
    recommendations = recommend_actions(
        electricity=request.electricity,
        diesel=request.diesel,
        petrol=request.petrol,
        transport=request.transport
    )
    
    # Sustainability Score
    # max(0, 100 - total_emission / 10)
    score = max(0, 100 - emissions["total_emission"] / 10)

    # Save to database
    save_emission_record(
        db,
        company_name=request.company_name,
        electricity=request.electricity,
        diesel=request.diesel,
        petrol=request.petrol,
        transport=request.transport,
        total_emission=emissions["total_emission"],
        predicted_emission=predicted,
        anomaly_status=anomaly_status
    )
    
    return {
        "emission_breakdown": {
            "electricity_emission": float(emissions["electricity_emission"]),
            "diesel_emission": float(emissions["diesel_emission"]),
            "petrol_emission": float(emissions["petrol_emission"]),
            "transport_emission": float(emissions["transport_emission"]),
            "total_emission": float(emissions["total_emission"])
        },
        "predicted_emission": float(predicted),
        "sustainability_score": float(score),
        "anomaly_status": anomaly_status,
        "recommendations": recommendations
    }

@app.post("/upload-bill")
async def upload_bill(file: UploadFile = File(...)):
    if not file.filename.endswith((".jpg", ".png", ".jpeg")):
        raise HTTPException(status_code=400, detail="Only JPG/PNG images supported")
        
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        
    file_path = os.path.join(upload_dir, file.filename)
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
        
    extracted_kwh = extract_units(file_path)
    
    # Clean up
    if os.path.exists(file_path):
        os.remove(file_path)
        
    return {"extracted_kwh": extracted_kwh}

@app.get("/dashboard-data")
def get_dashboard_data(db: Session = Depends(get_db)):
    records = get_all_emissions(db)
    total_emissions = sum([r.total_emission for r in records])
    avg_emissions = total_emissions / len(records) if records else 0
    total_electricity = sum([r.electricity_kwh for r in records])
    
    return {
        "total_records": len(records),
        "total_emissions_kg_co2": total_emissions,
        "average_emission_kg_co2": avg_emissions,
        "total_electricity_kwh": total_electricity,
        "records": records
    }

@app.get("/download-report")
def download_report(company_name: str, db: Session = Depends(get_db)):
    # Fetch last record for this company
    records = get_emission_history(db, company_name)
    if not records:
        raise HTTPException(status_code=404, detail="Company not found or no data available")
        
    last_record = records[-1]
    
    data = {
        "emission_breakdown": {
            "electricity_emission": last_record.electricity_kwh * 0.82,
            "diesel_emission": last_record.diesel_litre * 2.68,
            "petrol_emission": last_record.petrol_litre * 2.31,
            "transport_emission": last_record.transport_km * 0.12,
            "total_emission": last_record.total_emission
        },
        "predicted_emission": last_record.predicted_emission,
        "anomaly_status": last_record.anomaly_status,
        "recommendations": recommend_actions(
            last_record.electricity_kwh,
            last_record.diesel_litre,
            last_record.petrol_litre,
            last_record.transport_km
        )
    }
    
    # Generate report
    pdf_path = generate_report(company_name, data)
    
    if os.path.exists(pdf_path):
        return FileResponse(path=pdf_path, filename=f"{company_name}_carbon_report.pdf", media_type='application/pdf')
    else:
        raise HTTPException(status_code=500, detail="Failed to generate report")

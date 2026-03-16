from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
from datetime import datetime

def generate_report(company_name: str, data: dict) -> str:
    """
    Generate PDF report containing emission breakdown and recommendations.
    Returns the file path to the generated PDF.
    """
    reports_dir = "reports"
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(reports_dir, f"{company_name}_report_{timestamp}.pdf")

    c = canvas.Canvas(file_path, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, f"Carbon Emission Report: {company_name}")
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 70, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Breakdown
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 100, "Emission Breakdown (kg CO2)")
    
    c.setFont("Helvetica", 12)
    breakdown = data.get("emission_breakdown", {})
    y_pos = height - 130
    c.drawString(70, y_pos, f"Electricity: {breakdown.get('electricity_emission', 0):.2f}")
    y_pos -= 20
    c.drawString(70, y_pos, f"Diesel: {breakdown.get('diesel_emission', 0):.2f}")
    y_pos -= 20
    c.drawString(70, y_pos, f"Petrol: {breakdown.get('petrol_emission', 0):.2f}")
    y_pos -= 20
    c.drawString(70, y_pos, f"Transport: {breakdown.get('transport_emission', 0):.2f}")
    
    y_pos -= 30
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, f"Total Calculated Emission: {breakdown.get('total_emission', 0):.2f} kg CO2")
    
    y_pos -= 20
    c.drawString(50, y_pos, f"Predicted Emission (ML Model): {data.get('predicted_emission', 0):.2f} kg CO2")
    
    y_pos -= 20
    if "anomaly_status" in data:
        c.drawString(50, y_pos, f"Anomaly Check: {data.get('anomaly_status', 'normal').upper()}")
    
    # Recommendations
    y_pos -= 40
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_pos, "AI Sustainability Recommendations:")
    
    c.setFont("Helvetica", 12)
    y_pos -= 20
    recommendations = data.get("recommendations", [])
    if not recommendations:
        c.drawString(70, y_pos, "No recommendations at this time.")
    else:
        for rec in recommendations:
            c.drawString(70, y_pos, f"- {rec}")
            y_pos -= 20

    c.showPage()
    c.save()

    return file_path

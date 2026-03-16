# Carbon Tracker Backend

Modular FastAPI server for tracking and analyzing carbon emissions.

## Installation

Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Backend Application

Start the backend server on port 8001:
```bash
uvicorn main:app --reload --port 8001
```

## Running the Dashboard

Start the AI Dashboard UI:
```bash
python -m streamlit run dashboard.py
```

## API Documentation

Once running, access the Interactive API documentation at:
```text
http://127.0.0.1:8000/docs
```

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from emission_engine import EMISSION_FACTORS

model = RandomForestRegressor()

def train_model():
    """
    Train the Random Forest model using generated synthetic data.
    """
    np.random.seed(42)
    
    data = pd.DataFrame({
        "electricity": np.random.randint(200, 1000, 200),
        "diesel": np.random.randint(10, 100, 200),
        "petrol": np.random.randint(5, 50, 200),
        "transport": np.random.randint(50, 500, 200)
    })
    
    data["emission"] = (
        data["electricity"] * EMISSION_FACTORS["electricity"] +
        data["diesel"] * EMISSION_FACTORS["diesel"] +
        data["petrol"] * EMISSION_FACTORS["petrol"] +
        data["transport"] * EMISSION_FACTORS["transport"]
    )
    
    X = data[["electricity", "diesel", "petrol", "transport"]]
    y = data["emission"]
    
    model.fit(X, y)

def predict_emission(electricity: float, diesel: float, petrol: float, transport: float) -> float:
    """
    Predict emissions based on input factors.
    """
    sample = pd.DataFrame({
        "electricity": [electricity],
        "diesel": [diesel],
        "petrol": [petrol],
        "transport": [transport]
    })
    
    prediction = model.predict(sample)
    
    return float(prediction[0])

# Automatically train the model when the module is loaded
train_model()

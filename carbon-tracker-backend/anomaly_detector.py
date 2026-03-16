import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

# Train the global anomaly model when the module loads
anomaly_model = IsolationForest(contamination=0.05)

def train_anomaly_model():
    """
    Train the Isolation Forest model using generated synthetic data.
    """
    np.random.seed(42)
    
    data = pd.DataFrame({
        "electricity": np.random.randint(200, 1000, 200),
        "diesel": np.random.randint(10, 100, 200),
        "petrol": np.random.randint(5, 50, 200),
        "transport": np.random.randint(50, 500, 200)
    })
    X = data[["electricity", "diesel", "petrol", "transport"]]
    
    anomaly_model.fit(X)

def detect_anomaly(data: dict) -> str:
    """
    Detect if the given energy consumption data is anomalous.
    Data should contain: electricity, diesel, petrol, transport
    """
    sample = pd.DataFrame({
        "electricity": [data.get("electricity", 0)],
        "diesel": [data.get("diesel", 0)],
        "petrol": [data.get("petrol", 0)],
        "transport": [data.get("transport", 0)]
    })
    
    prediction = anomaly_model.predict(sample)
    
    # IsolationForest returns -1 for outliers and 1 for inliers.
    if prediction[0] == -1:
        return "anomaly"
    else:
        return "normal"

# Train automatically
train_anomaly_model()

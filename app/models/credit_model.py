# app/models/credit_model.py
import joblib
import pandas as pd
import numpy as np

class CreditModel:
    def __init__(self, model_path: str):
        loaded = joblib.load(model_path)
        if isinstance(loaded, dict):
            # Jika artifact adalah dict (seperti di train_model.py yang benar)
            self.model = loaded["model"]
            self.features = loaded.get("features", ["age", "income", "loan_amount", "late_payment"])
        else:
            # Jika langsung model (file lama atau error save)
            self.model = loaded
            self.features = ["age", "income", "loan_amount", "late_payment"]  # Default nama fitur
        print(f"Model loaded with features: {self.features}")
        
    def predict_default_probability(self, features: list[float]) -> float:
        # Buat DataFrame dengan nama fitur untuk hindari warning sklearn
        input_data = pd.DataFrame([features], columns=self.features)
        return self.model.predict_proba(input_data)[0][1]
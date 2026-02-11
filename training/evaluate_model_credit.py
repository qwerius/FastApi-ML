import pandas as pd
from sklearn.metrics import roc_auc_score
import joblib

# =========================
# 1. LOAD MODEL
# =========================
model = joblib.load("artifacts/credit_model.pkl")

# =========================
# 2. DATA TEST (HARUS KONSISTEN)
# =========================
data = pd.DataFrame({
    "age": [32, 48, 26, 54],
    "income": [9, 14, 5, 17],
    "loan_amount": [8, 5, 11, 4],
    "late_payment": [1, 0, 1, 0],
    "default": [1, 0, 1, 0]
})

X_test = data[["age", "income", "loan_amount", "late_payment"]]
y_true = data["default"]

# =========================
# 3. PREDICT PROBABILITY
# =========================
y_prob = model.predict_proba(X_test)[:, 1]

# =========================
# 4. HITUNG AUC
# =========================
auc = roc_auc_score(y_true, y_prob)

print(f"📊 AUC SCORE: {auc:.4f}")

if auc >= 0.75:
    print("✅ MODEL LAYAK PRODUKSI")
else:
    print("❌ MODEL TIDAK LAYAK, PERLU TRAINING ULANG")

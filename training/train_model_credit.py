import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
import joblib
import os

# =========================
# 0. SETUP
# =========================
os.makedirs("artifacts", exist_ok=True)

# =========================
# 1. DATA (CONTOH REALISTIS)
# =========================
data = pd.DataFrame({
    "age": [25, 40, 35, 50, 23, 60, 45, 30, 55, 28],
    "income": [5, 12, 8, 15, 4, 20, 10, 6, 18, 7],
    "loan_amount": [10, 5, 7, 4, 12, 3, 6, 9, 4, 8],
    "late_payment": [1, 0, 1, 0, 1, 0, 0, 1, 0, 1],

    # TARGET:
    # 1 = GAGAL BAYAR (DEFAULT)
    # 0 = BAYAR LUNAS
    "default": [1, 0, 1, 0, 1, 0, 0, 1, 0, 1]
})

FEATURE_COLUMNS = ["age", "income", "loan_amount", "late_payment"]
TARGET_COLUMN = "default"

X = data[FEATURE_COLUMNS]
y = data[TARGET_COLUMN]

# =========================
# 2. DEFINISI LABEL (KONTRAK WAJIB)
# =========================
LABEL_MEANING = {
    0: "paid",
    1: "default"
}

# =========================
# 3. SPLIT DATA
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# =========================
# 4. TRAIN MODEL
# =========================
model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

# =========================
# 5. SIMPAN MODEL + METADATA
# =========================
artifact = {
    "model": model,
    "features": FEATURE_COLUMNS,
    "target": TARGET_COLUMN,
    "label_meaning": LABEL_MEANING,
    "positive_class": 1  # eksplisit: class 1 = gagal bayar
}

joblib.dump(artifact, "artifacts/credit_model.pkl")

print("✅ Model + metadata disimpan ke artifacts/credit_model.pkl")
print("📌 Label contract:", LABEL_MEANING)

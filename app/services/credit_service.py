from app.models.credit_model import CreditModel

model = CreditModel("artifacts/credit_model.pkl")

def infer_credit_risk(age, income, loan_amount, late_payment):
    prob = model.predict_default_probability([
        age,
        income,
        loan_amount,
        late_payment
    ])

    risk_score = int(prob * 100)

    if prob >= 0.7:
        conclusion = "RISIKO TINGGI (kemungkinan default besar)"
    elif prob >= 0.4:
        conclusion = "RISIKO SEDANG"
    else:
        conclusion = "RISIKO RENDAH"

    return prob, risk_score, conclusion
from fastapi import APIRouter
from app.schemas.credit import CreditRequest, CreditResponse
from app.services.credit_service import infer_credit_risk


router = APIRouter()

@router.post("/predict-credit", response_model=CreditResponse)
def predict(data: CreditRequest):
    prob, score, conclusion = infer_credit_risk(
        data.age,
        data.income,
        data.loan_amount,
        data.late_payment
    )

    return CreditResponse(
        default_probability=round(prob, 4),  # float HASIL MODEL
        risk_score=score,                    # int HASIL MODEL
        conclusion=conclusion                # str HASIL LOGIC
    )
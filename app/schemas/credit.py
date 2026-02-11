from pydantic import BaseModel

class CreditRequest(BaseModel):
    age: int
    income: float
    loan_amount: float
    late_payment: int
    
class CreditResponse(BaseModel):
    default_probability: float
    risk_score: int
    conclusion: str
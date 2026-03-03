
from fastapi import FastAPI
from pydantic import BaseModel
from ml.inference.predict import predict_risk, get_model_version

app = FastAPI(title="Enterprise Underwriting SaaS - S3 MLOps")

class UnderwritingInput(BaseModel):
    system_size_kw: float
    capex_total: float
    debt_ratio: float
    dscr: float
    ppa_rate: float
    irradiance: float
    degradation_rate: float
    counterparty_score: float
    construction_months: float
    opex_annual: float

@app.get("/health")
def health():
    return {"status": "running", "model_version": get_model_version()}

@app.post("/ml-risk")
def ml_risk(data: UnderwritingInput):
    return predict_risk(data.dict())

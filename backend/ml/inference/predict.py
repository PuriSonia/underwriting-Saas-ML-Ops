
from ml.utils.s3_model_store import download_latest_model
import pandas as pd

FEATURE_COLUMNS = [
    "system_size_kw","capex_total","debt_ratio","dscr",
    "ppa_rate","irradiance","degradation_rate",
    "counterparty_score","construction_months","opex_annual"
]

model, model_version = download_latest_model()

def predict_risk(input_dict):
    global model, model_version
    if not model:
        return {"error": "No model available in S3."}

    df = pd.DataFrame([input_dict])[FEATURE_COLUMNS]
    probability = model.predict_proba(df)[0][1]

    return {
        "risk_probability": float(probability),
        "risk_score": round(probability*100,2),
        "model_version": model_version
    }

def get_model_version():
    return model_version

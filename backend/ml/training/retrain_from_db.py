
import pandas as pd
import os
import datetime
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from ml.utils.s3_model_store import upload_model

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

def retrain():
    df = pd.read_sql("SELECT * FROM underwriting_projects WHERE actual_default IS NOT NULL", engine)
    if df.empty:
        print("No labeled data available.")
        return

    features = [
        "system_size_kw","capex_total","debt_ratio","dscr",
        "ppa_rate","irradiance","degradation_rate",
        "counterparty_score","construction_months","opex_annual"
    ]

    X = df[features]
    y = df["actual_default"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

    model = GradientBoostingClassifier()
    model.fit(X_train, y_train)

    preds = model.predict_proba(X_test)[:,1]
    auc = roc_auc_score(y_test, preds)

    version = f"v{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    upload_model(model, version)

    print(f"Uploaded model version {version} with AUC {auc}")

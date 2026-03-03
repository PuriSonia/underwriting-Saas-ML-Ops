
import boto3
import os
import joblib
import tempfile

s3 = boto3.client("s3")
BUCKET = os.getenv("MODEL_BUCKET")

def upload_model(model, version):
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        joblib.dump(model, tmp.name)
        s3.upload_file(tmp.name, BUCKET, f"models/{version}.pkl")

def download_latest_model():
    response = s3.list_objects_v2(Bucket=BUCKET, Prefix="models/")
    if "Contents" not in response:
        return None, None

    files = sorted(response["Contents"], key=lambda x: x["LastModified"], reverse=True)
    latest_key = files[0]["Key"]
    version = latest_key.split("/")[-1].replace(".pkl", "")

    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        s3.download_file(BUCKET, latest_key, tmp.name)
        model = joblib.load(tmp.name)

    return model, version

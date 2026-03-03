# Underwriting SaaS (FastAPI) + AWS MLOps Infra (Terraform) — UK (eu-west-2)

This repo combines:
- **App**: FastAPI underwriting backend with S3 model storage + retraining scripts (`/backend`)
- **Infra**: Terraform to deploy AWS resources in **London (eu-west-2)** (`/infra`)
  - ECS Fargate Service behind an ALB (HTTP for now)
  - ECR repo for image
  - RDS Postgres
  - S3 bucket for model artifacts
  - IAM role to allow ECS to read/write model bucket

## 1) Build & push Docker image to ECR
First deploy infra to create ECR, then push the image.

### Deploy infra
```bash
cd infra
terraform init
terraform apply
```

Terraform will output `ecr_repo` and `app_url`.

### Login to ECR and push
```bash
AWS_REGION=eu-west-2
ECR_REPO=<paste ecr_repo output>

aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $(echo $ECR_REPO | cut -d/ -f1)

docker build -t underwriting:latest .
docker tag underwriting:latest ${ECR_REPO}:latest
docker push ${ECR_REPO}:latest
```

## 2) Update ECS to pull the image
Re-run terraform to update task definition (defaults to `image_tag=latest`):
```bash
cd infra
terraform apply
```

## 3) Test
Open the URL from `app_url` output:
- `GET /health`
- `POST /predict` (see backend/main.py for schema)

## 4) MLOps model storage
The service uses env var `MODEL_BUCKET` to read/write models.
Retraining script entry:
- `backend/jobs/run_retraining.py`

You can run retraining as an ECS task later (add scheduled task) or run locally with AWS credentials.

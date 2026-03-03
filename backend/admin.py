
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models_multitenant import Organization

router = APIRouter()

@router.get("/admin")
def admin_dashboard(db: Session = Depends(get_db)):
    org_count = db.query(Organization).count()

    return {
        "status": "ForecastIQ Admin",
        "organizations": org_count
    }


from fastapi import Request, HTTPException
from sqlalchemy.orm import Session
from models_multitenant import APIKey
from database import get_db  # ensure you have get_db in your project

async def api_key_auth_middleware(request: Request, call_next):
    if request.url.path.startswith("/health") or request.url.path.startswith("/admin"):
        return await call_next(request)

    api_key = request.headers.get("x-api-key")
    if not api_key:
        raise HTTPException(status_code=401, detail="API key missing")

    db: Session = next(get_db())
    key_record = db.query(APIKey).filter(APIKey.key == api_key).first()

    if not key_record:
        raise HTTPException(status_code=403, detail="Invalid API key")

    request.state.organization_id = key_record.organization_id

    response = await call_next(request)
    return response

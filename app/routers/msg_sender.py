from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.msg_sender import SmsMessage
from app.crud.msg_sender import send_sms_message

router = APIRouter(prefix="/msg_sender", tags=["msg_sender"])

@router.post("/")
def send_sms(payload: SmsMessage, db: Session = Depends(get_db)):
    result = send_sms_message(db, payload.model_dump())
    
    if isinstance(result, dict) and result.get("status") == "error":
        raise HTTPException(status_code=400, detail=result.get("detail"))
    elif not result:
        raise HTTPException(status_code=404, detail="Client or template configuration not found")
    
    return result

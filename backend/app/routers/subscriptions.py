from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID
from app.database import get_db
from app.models import Subscription, Case
from app.services.notifier import send_subscription_confirmation

router = APIRouter()


class SubscriptionCreateRequest(BaseModel):
    case_id: UUID
    email: Optional[EmailStr] = None
    whatsapp: Optional[str] = None


class SubscriptionResponse(BaseModel):
    id: UUID
    case_id: UUID
    email: Optional[str] = None
    whatsapp: Optional[str] = None

    model_config = {"from_attributes": True}


@router.post("", response_model=SubscriptionResponse)
def create_subscription(req: SubscriptionCreateRequest, db: Session = Depends(get_db)):
    if not req.email and not req.whatsapp:
        raise HTTPException(status_code=400, detail="Email or WhatsApp number required")

    case = db.query(Case).filter(Case.id == req.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    existing = db.query(Subscription).filter(
        Subscription.case_id == req.case_id,
        Subscription.email == req.email,
    ).first()
    if existing:
        return existing

    sub = Subscription(
        case_id=req.case_id,
        email=req.email,
        whatsapp=req.whatsapp,
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)

    if req.email:
        send_subscription_confirmation(
            to_email=req.email,
            case_title=case.title,
            case_url=f"https://adaaltpk.com/cases/{case.id}",
        )

    return sub


@router.delete("/{subscription_id}")
def unsubscribe(subscription_id: UUID, db: Session = Depends(get_db)):
    sub = db.query(Subscription).filter(Subscription.id == subscription_id).first()
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    db.delete(sub)
    db.commit()
    return {"detail": "Unsubscribed successfully"}

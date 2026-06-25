from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime, timedelta
import re
from app.database import get_db
from app.models import RTIRequest, Case
from app.services.rti_generator import generate_rti_pdf, get_authority_for_province
from app.services.notifier import send_rti_email

router = APIRouter()


class RTICreateRequest(BaseModel):
    case_id: UUID
    requester_name: str
    requester_cnic: Optional[str] = None
    requester_email: EmailStr
    authority_type: str = "police"


class RTIResponse(BaseModel):
    id: UUID
    case_id: UUID
    requester_name: Optional[str] = None
    requester_email: str
    authority_name: str
    authority_email: str
    province: Optional[str] = None
    sent_at: datetime
    due_date: Optional[datetime] = None
    response_received: bool
    ignored: bool
    pdf_url: Optional[str] = None

    model_config = {"from_attributes": True}


@router.post("/generate", response_model=RTIResponse)
def generate_rti(req: RTICreateRequest, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == req.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    province = case.location_province or "Punjab"
    authority_name, authority_email = get_authority_for_province(province, req.authority_type)

    now = datetime.utcnow()
    rti = RTIRequest(
        case_id=req.case_id,
        requester_name=req.requester_name,
        requester_email=req.requester_email,
        authority_name=authority_name,
        authority_email=authority_email,
        province=province,
        sent_at=now,
        due_date=now + timedelta(days=30),
    )
    db.add(rti)
    db.commit()
    db.refresh(rti)
    return rti


@router.post("/send", response_model=RTIResponse)
def send_rti(req: RTICreateRequest, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == req.case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    province = case.location_province or "Punjab"
    authority_name, authority_email = get_authority_for_province(province, req.authority_type)

    now = datetime.utcnow()
    rti = RTIRequest(
        case_id=req.case_id,
        requester_name=req.requester_name,
        requester_email=req.requester_email,
        authority_name=authority_name,
        authority_email=authority_email,
        province=province,
        sent_at=now,
        due_date=now + timedelta(days=30),
    )
    db.add(rti)
    db.commit()
    db.refresh(rti)

    try:
        send_rti_email(
            requester_name=req.requester_name,
            requester_email=req.requester_email,
            case_title=case.title,
            case_number=case.case_number,
            province=province,
            authority_type=req.authority_type,
            rti_id=str(rti.id),
        )
    except Exception as e:
        print(f"Failed to send RTI email: {e}")

    return rti


@router.get("")
def list_rtis(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    ignored: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    query = db.query(RTIRequest)
    if ignored is not None:
        query = query.filter(RTIRequest.ignored == ignored)
    total = query.count()
    rtis = query.order_by(RTIRequest.sent_at.desc()).offset(skip).limit(limit).all()
    return {"total": total, "rtis": rtis}


@router.get("/ignored")
def list_ignored_rtis(db: Session = Depends(get_db)):
    rtis = db.query(RTIRequest).filter(
        RTIRequest.ignored == True
    ).order_by(RTIRequest.sent_at.desc()).all()
    result = []
    for rti in rtis:
        case = db.query(Case).filter(Case.id == rti.case_id).first()
        days_overdue = (datetime.utcnow() - rti.due_date).days if rti.due_date else 0
        result.append({
            "rti_id": str(rti.id),
            "case_title": case.title if case else "Unknown",
            "case_id": str(rti.case_id),
            "authority_name": rti.authority_name,
            "authority_email": rti.authority_email,
            "sent_at": rti.sent_at.isoformat() if rti.sent_at else None,
            "due_date": rti.due_date.isoformat() if rti.due_date else None,
            "days_overdue": days_overdue,
        })
    return result


@router.get("/{rti_id}", response_model=RTIResponse)
def get_rti(rti_id: UUID, db: Session = Depends(get_db)):
    rti = db.query(RTIRequest).filter(RTIRequest.id == rti_id).first()
    if not rti:
        raise HTTPException(status_code=404, detail="RTI request not found")
    return rti


@router.get("/{rti_id}/download")
def download_rti_pdf(rti_id: UUID, db: Session = Depends(get_db)):
    rti = db.query(RTIRequest).filter(RTIRequest.id == rti_id).first()
    if not rti:
        raise HTTPException(status_code=404, detail="RTI request not found")

    case = db.query(Case).filter(Case.id == rti.case_id).first()

    pdf_buffer = generate_rti_pdf(
        requester_name=rti.requester_name or "Anonymous",
        requester_email=rti.requester_email,
        case_title=case.title if case else "Unknown Case",
        case_details={},
        province=rti.province or "Punjab",
        authority_type="police",
    )

    return StreamingResponse(
        pdf_buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=rti_request_{rti_id}.pdf"
        },
    )

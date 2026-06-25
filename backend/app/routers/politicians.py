from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func
from pydantic import BaseModel
from uuid import UUID
from app.database import get_db
from app.models import Politician, Bill, Vote

router = APIRouter()


class PoliticianResponse(BaseModel):
    id: UUID
    name: str
    party: str
    constituency: Optional[str] = None
    province: Optional[str] = None
    assembly: Optional[str] = None
    photo_url: Optional[str] = None
    contact_email: Optional[str] = None
    gbv_score: Optional[float] = None
    attendance_rate: Optional[float] = None

    model_config = {"from_attributes": True}


class VoteDetail(BaseModel):
    bill_title: str
    bill_category: Optional[str] = None
    vote_date: Optional[str] = None
    vote: str

    model_config = {"from_attributes": True}


class PoliticianDetailResponse(BaseModel):
    id: UUID
    name: str
    party: str
    constituency: Optional[str] = None
    province: Optional[str] = None
    assembly: Optional[str] = None
    photo_url: Optional[str] = None
    contact_email: Optional[str] = None
    gbv_score: Optional[float] = None
    attendance_rate: Optional[float] = None
    votes: list[VoteDetail] = []

    model_config = {"from_attributes": True}


class BillResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    vote_date: Optional[str] = None
    assembly: str
    category: Optional[str] = None

    model_config = {"from_attributes": True}


@router.get("", response_model=list[PoliticianResponse])
def list_politicians(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    party: Optional[str] = None,
    assembly: Optional[str] = None,
    province: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Politician)
    if party:
        query = query.filter(Politician.party.ilike(f"%{party}%"))
    if assembly:
        query = query.filter(Politician.assembly == assembly)
    if province:
        query = query.filter(Politician.province.ilike(f"%{province}%"))
    if search:
        query = query.filter(
            Politician.name.ilike(f"%{search}%") |
            Politician.party.ilike(f"%{search}%")
        )
    politicians = query.order_by(Politician.name).offset(skip).limit(limit).all()

    result = []
    for p in politicians:
        votes = db.query(Vote).filter(Vote.politician_id == p.id).all()
        total = len(votes)
        yes_votes = sum(1 for v in votes if v.vote == "yes")
        present = sum(1 for v in votes if v.vote in ("yes", "no", "abstain"))
        gbv_score = (yes_votes / total * 100) if total > 0 else None
        attendance = (present / total * 100) if total > 0 else None
        result.append(PoliticianResponse(
            id=p.id, name=p.name, party=p.party,
            constituency=p.constituency, province=p.province,
            assembly=p.assembly, photo_url=p.photo_url,
            contact_email=p.contact_email,
            gbv_score=round(gbv_score, 1) if gbv_score is not None else None,
            attendance_rate=round(attendance, 1) if attendance is not None else None,
        ))
    return result


@router.get("/{politician_id}", response_model=PoliticianDetailResponse)
def get_politician(politician_id: UUID, db: Session = Depends(get_db)):
    politician = db.query(Politician).options(
        joinedload(Politician.votes).joinedload(Vote.bill)
    ).filter(Politician.id == politician_id).first()

    if not politician:
        raise HTTPException(status_code=404, detail="Politician not found")

    votes = [
        VoteDetail(
            bill_title=v.bill.title,
            bill_category=v.bill.category,
            vote_date=v.bill.vote_date.isoformat() if v.bill.vote_date else None,
            vote=v.vote,
        )
        for v in politician.votes
    ]

    total = len(votes)
    yes_votes = sum(1 for v in politician.votes if v.vote == "yes")
    present = sum(1 for v in politician.votes if v.vote in ("yes", "no", "abstain"))
    gbv_score = (yes_votes / total * 100) if total > 0 else None
    attendance = (present / total * 100) if total > 0 else None

    data = {
        "id": politician.id,
        "name": politician.name,
        "party": politician.party,
        "constituency": politician.constituency,
        "province": politician.province,
        "assembly": politician.assembly,
        "photo_url": politician.photo_url,
        "contact_email": politician.contact_email,
        "gbv_score": round(gbv_score, 1) if gbv_score is not None else None,
        "attendance_rate": round(attendance, 1) if attendance is not None else None,
        "votes": votes,
    }
    return PoliticianDetailResponse(**data)


@router.get("/bills/list", response_model=list[BillResponse])
def list_bills(
    category: Optional[str] = None,
    assembly: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Bill)
    if category:
        query = query.filter(Bill.category == category)
    if assembly:
        query = query.filter(Bill.assembly == assembly)
    bills = query.order_by(desc(Bill.vote_date)).all()
    return bills

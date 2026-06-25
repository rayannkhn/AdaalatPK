from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from pydantic import BaseModel
from uuid import UUID
from datetime import date, datetime
from app.database import get_db
from app.models import Case, CaseEvent, RTIRequest
from app.seed import seed_database

router = APIRouter()


class CaseResponse(BaseModel):
    id: UUID
    title: str
    victim_name: Optional[str] = None
    victim_age: Optional[int] = None
    victim_gender: Optional[str] = None
    accused_name: Optional[str] = None
    location_city: Optional[str] = None
    location_district: Optional[str] = None
    location_province: Optional[str] = None
    incident_date: Optional[date] = None
    case_number: Optional[str] = None
    current_status: str
    verdict: Optional[str] = None
    sources: list
    victim_photo_url: Optional[str] = None
    accused_photo_url: Optional[str] = None
    category: str = "case"
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CaseListResponse(BaseModel):
    total: int
    cases: list[CaseResponse]


class CaseEventResponse(BaseModel):
    id: UUID
    case_id: UUID
    status: str
    description: Optional[str] = None
    source_url: Optional[str] = None
    event_date: Optional[date] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class CaseDetailResponse(CaseResponse):
    events: list[CaseEventResponse] = []


@router.get("", response_model=CaseListResponse)
def list_cases(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    province: Optional[str] = None,
    search: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Case)
    if status:
        query = query.filter(Case.current_status == status)
    if province:
        query = query.filter(Case.location_province.ilike(f"%{province}%"))
    if category:
        query = query.filter(Case.category == category)
    if search:
        query = query.filter(
            Case.title.ilike(f"%{search}%") |
            Case.victim_name.ilike(f"%{search}%") |
            Case.accused_name.ilike(f"%{search}%")
        )

    total = query.count()
    cases = query.order_by(Case.incident_date.desc().nullslast()).offset(skip).limit(limit).all()
    return {"total": total, "cases": cases}


@router.get("/{case_id}", response_model=CaseDetailResponse)
def get_case(case_id: UUID, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@router.get("/{case_id}/events", response_model=list[CaseEventResponse])
def get_case_events(case_id: UUID, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    events = db.query(CaseEvent).filter(
        CaseEvent.case_id == case_id
    ).order_by(desc(CaseEvent.event_date)).all()
    return events


@router.get("/stats/summary")
def get_case_stats(db: Session = Depends(get_db)):
    total = db.query(Case).count()
    status_counts = {}
    for status_val in ["reported", "fir_filed", "arrested", "trial", "verdict", "appeal"]:
        count = db.query(Case).filter(Case.current_status == status_val).count()
        if count > 0:
            status_counts[status_val] = count

    convicted = db.query(Case).filter(Case.verdict == "convicted").count()
    acquitted = db.query(Case).filter(Case.verdict == "acquitted").count()
    rti_filed = db.query(func.count(RTIRequest.id)).scalar()

    return {
        "total_cases": total,
        "by_status": status_counts,
        "convicted": convicted,
        "acquitted": acquitted,
        "rti_filed": rti_filed,
        "conviction_rate": round((convicted / total * 100), 1) if total > 0 else 0,
    }


@router.post("/seed")
def seed_data():
    seed_database()
    return {"detail": "Database seeded successfully"}


@router.post("/scrape")
def trigger_scrape(background_tasks: BackgroundTasks):
    from app.tasks.scrape_news import scrape_and_store
    background_tasks.add_task(scrape_and_store)
    return {"detail": "Scrape started in background. Check logs for results."}

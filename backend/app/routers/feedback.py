from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID
from app.database import get_db

router = APIRouter()


class IssueReport(BaseModel):
    case_id: Optional[str] = None
    reporter_name: Optional[str] = None
    reporter_email: Optional[str] = None
    issue_type: str = "incorrect_info"
    description: str


@router.post("/report-issue")
def report_issue(report: IssueReport):
    print(f"Issue reported: {report.model_dump()}")
    return {"detail": "Report received. We will review it within 48 hours."}

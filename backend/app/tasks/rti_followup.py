from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import RTIRequest, Case, CaseEvent
from app.tasks import celery_app


@celery_app.task
def check_due_rtis():
    db: Session = SessionLocal()
    now = datetime.now(timezone.utc)
    marked_ignored = 0

    try:
        overdue = db.query(RTIRequest).filter(
            RTIRequest.due_date < now,
            RTIRequest.response_received == False,
            RTIRequest.ignored == False,
        ).all()

        for rti in overdue:
            rti.ignored = True
            marked_ignored += 1

            case = db.query(Case).filter(Case.id == rti.case_id).first()
            if case:
                event = CaseEvent(
                    case_id=case.id,
                    status="reported",
                    description=f"RTI request to {rti.authority_name} was ignored (no response within 30 days)",
                    source_url=None,
                    event_date=datetime.now().date(),
                )
                db.add(event)

        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

    return {"rtis_marked_ignored": marked_ignored}

import uuid
import json
from datetime import date, datetime
from sqlalchemy import (
    Column, String, Integer, Date, DateTime, Boolean, Text, ForeignKey, TypeDecorator
)
from sqlalchemy.orm import relationship
from app.database import Base


class GUID(TypeDecorator):
    impl = String(36)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return uuid.UUID(value)


class JSONType(TypeDecorator):
    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return json.dumps(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return json.loads(value)


class Case(Base):
    __tablename__ = "cases"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    title = Column(String(500))
    victim_name = Column(String(200), nullable=True)
    victim_age = Column(Integer, nullable=True)
    victim_gender = Column(String(20), nullable=True)
    accused_name = Column(String(200), nullable=True)
    location_city = Column(String(100), nullable=True)
    location_district = Column(String(100), nullable=True)
    location_province = Column(String(50), nullable=True)
    incident_date = Column(Date, nullable=True)
    case_number = Column(String(100), nullable=True)
    current_status = Column(String(50), default="reported")
    verdict = Column(String(50), nullable=True)
    sources = Column(JSONType, default=list)
    victim_photo_url = Column(String(500), nullable=True)
    accused_photo_url = Column(String(500), nullable=True)
    category = Column(String(20), default="case")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    events = relationship("CaseEvent", back_populates="case", cascade="all, delete-orphan")
    rti_requests = relationship("RTIRequest", back_populates="case", cascade="all, delete-orphan")
    subscriptions = relationship("Subscription", back_populates="case", cascade="all, delete-orphan")


class CaseEvent(Base):
    __tablename__ = "case_events"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    case_id = Column(GUID, ForeignKey("cases.id"), nullable=False)
    status = Column(String(50))
    description = Column(Text, nullable=True)
    source_url = Column(String(500), nullable=True)
    event_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    case = relationship("Case", back_populates="events")


class RTIRequest(Base):
    __tablename__ = "rti_requests"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    case_id = Column(GUID, ForeignKey("cases.id"), nullable=False)
    requester_email = Column(String(200))
    requester_name = Column(String(200), nullable=True)
    authority_name = Column(String(200))
    authority_email = Column(String(200))
    province = Column(String(50))
    sent_at = Column(DateTime, default=datetime.utcnow)
    due_date = Column(DateTime, nullable=True)
    response_received = Column(Boolean, default=False)
    response_at = Column(DateTime, nullable=True)
    ignored = Column(Boolean, default=False)
    pdf_url = Column(String(500), nullable=True)

    case = relationship("Case", back_populates="rti_requests")


class Politician(Base):
    __tablename__ = "politicians"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    name = Column(String(200))
    party = Column(String(100))
    constituency = Column(String(200), nullable=True)
    province = Column(String(50), nullable=True)
    assembly = Column(String(50))
    photo_url = Column(String(500), nullable=True)
    contact_email = Column(String(200), nullable=True)

    votes = relationship("Vote", back_populates="politician", cascade="all, delete-orphan")


class Bill(Base):
    __tablename__ = "bills"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    title = Column(String(500))
    description = Column(Text, nullable=True)
    vote_date = Column(Date, nullable=True)
    assembly = Column(String(50))
    category = Column(String(100))

    votes = relationship("Vote", back_populates="bill", cascade="all, delete-orphan")


class Vote(Base):
    __tablename__ = "votes"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    politician_id = Column(GUID, ForeignKey("politicians.id"), nullable=False)
    bill_id = Column(GUID, ForeignKey("bills.id"), nullable=False)
    vote = Column(String(20))

    politician = relationship("Politician", back_populates="votes")
    bill = relationship("Bill", back_populates="votes")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(GUID, primary_key=True, default=uuid.uuid4)
    case_id = Column(GUID, ForeignKey("cases.id"), nullable=False)
    email = Column(String(200), nullable=True)
    whatsapp = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    case = relationship("Case", back_populates="subscriptions")

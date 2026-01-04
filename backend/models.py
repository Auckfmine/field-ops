from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime
import enum


class SiteStatus(str, enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    CLOSED = "closed"


class EquipmentStatus(str, enum.Enum):
    OPERATIONAL = "operational"
    MAINTENANCE = "maintenance"
    OFFLINE = "offline"


class InspectionStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    PASSED = "passed"
    FAILED = "failed"


class IncidentSeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(str, enum.Enum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    company_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    sites = relationship("Site", back_populates="owner")
    equipment = relationship("Equipment", back_populates="owner")
    inspections = relationship("Inspection", back_populates="owner")
    incidents = relationship("Incident", back_populates="owner")
    activities = relationship("Activity", back_populates="user")


class Site(Base):
    __tablename__ = "sites"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    location = Column(String)
    status = Column(SQLEnum(SiteStatus), default=SiteStatus.ACTIVE)
    supervisor = Column(String)
    crew_size = Column(Integer, default=0)
    safety_score = Column(Integer, default=90)
    budget = Column(Float, default=0)
    spent = Column(Float, default=0)
    start_date = Column(DateTime, default=datetime.utcnow)
    target_end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey("users.id"))

    owner = relationship("User", back_populates="sites")
    equipment = relationship("Equipment", back_populates="site", cascade="all, delete-orphan")
    inspections = relationship("Inspection", back_populates="site", cascade="all, delete-orphan")
    incidents = relationship("Incident", back_populates="site", cascade="all, delete-orphan")


class Equipment(Base):
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    category = Column(String)
    status = Column(SQLEnum(EquipmentStatus), default=EquipmentStatus.OPERATIONAL)
    serial_number = Column(String, nullable=True)
    last_service = Column(DateTime, nullable=True)
    next_service = Column(DateTime, nullable=True)
    utilization = Column(Float, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    site_id = Column(Integer, ForeignKey("sites.id"))
    owner_id = Column(Integer, ForeignKey("users.id"))

    site = relationship("Site", back_populates="equipment")
    owner = relationship("User", back_populates="equipment")


class Inspection(Base):
    __tablename__ = "inspections"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    inspector = Column(String)
    status = Column(SQLEnum(InspectionStatus), default=InspectionStatus.SCHEDULED)
    scheduled_for = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    site_id = Column(Integer, ForeignKey("sites.id"))
    owner_id = Column(Integer, ForeignKey("users.id"))

    site = relationship("Site", back_populates="inspections")
    owner = relationship("User", back_populates="inspections")


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    severity = Column(SQLEnum(IncidentSeverity), default=IncidentSeverity.LOW)
    status = Column(SQLEnum(IncidentStatus), default=IncidentStatus.OPEN)
    reported_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    site_id = Column(Integer, ForeignKey("sites.id"))
    owner_id = Column(Integer, ForeignKey("users.id"))

    site = relationship("Site", back_populates="incidents")
    owner = relationship("User", back_populates="incidents")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String)
    entity_type = Column(String)
    entity_name = Column(String)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))

    user = relationship("User", back_populates="activities")

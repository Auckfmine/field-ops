from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from models import SiteStatus, EquipmentStatus, InspectionStatus, IncidentSeverity, IncidentStatus


# Auth Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    company_name: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    company_name: Optional[str]
    avatar_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# Site Schemas
class SiteCreate(BaseModel):
    name: str
    location: str
    status: Optional[SiteStatus] = SiteStatus.ACTIVE
    supervisor: str
    crew_size: Optional[int] = 0
    safety_score: Optional[int] = 90
    budget: Optional[float] = 0
    start_date: Optional[datetime] = None
    target_end_date: Optional[datetime] = None


class SiteUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    status: Optional[SiteStatus] = None
    supervisor: Optional[str] = None
    crew_size: Optional[int] = None
    safety_score: Optional[int] = None
    budget: Optional[float] = None
    spent: Optional[float] = None
    start_date: Optional[datetime] = None
    target_end_date: Optional[datetime] = None


class SiteResponse(BaseModel):
    id: int
    name: str
    location: str
    status: SiteStatus
    supervisor: str
    crew_size: int
    safety_score: int
    budget: float
    spent: float
    start_date: datetime
    target_end_date: Optional[datetime]
    created_at: datetime
    equipment_count: int = 0
    open_incidents: int = 0

    class Config:
        from_attributes = True


# Equipment Schemas
class EquipmentCreate(BaseModel):
    name: str
    category: str
    status: Optional[EquipmentStatus] = EquipmentStatus.OPERATIONAL
    serial_number: Optional[str] = None
    last_service: Optional[datetime] = None
    next_service: Optional[datetime] = None
    utilization: Optional[float] = 0
    site_id: int


class EquipmentUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    status: Optional[EquipmentStatus] = None
    serial_number: Optional[str] = None
    last_service: Optional[datetime] = None
    next_service: Optional[datetime] = None
    utilization: Optional[float] = None
    site_id: Optional[int] = None


class EquipmentResponse(BaseModel):
    id: int
    name: str
    category: str
    status: EquipmentStatus
    serial_number: Optional[str]
    last_service: Optional[datetime]
    next_service: Optional[datetime]
    utilization: float
    site_id: int
    site_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Inspection Schemas
class InspectionCreate(BaseModel):
    title: str
    inspector: str
    status: Optional[InspectionStatus] = InspectionStatus.SCHEDULED
    scheduled_for: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    site_id: int


class InspectionUpdate(BaseModel):
    title: Optional[str] = None
    inspector: Optional[str] = None
    status: Optional[InspectionStatus] = None
    scheduled_for: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    site_id: Optional[int] = None


class InspectionResponse(BaseModel):
    id: int
    title: str
    inspector: str
    status: InspectionStatus
    scheduled_for: Optional[datetime]
    completed_at: Optional[datetime]
    notes: Optional[str]
    site_id: int
    site_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Incident Schemas
class IncidentCreate(BaseModel):
    title: str
    severity: Optional[IncidentSeverity] = IncidentSeverity.LOW
    status: Optional[IncidentStatus] = IncidentStatus.OPEN
    reported_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    summary: Optional[str] = None
    site_id: int


class IncidentUpdate(BaseModel):
    title: Optional[str] = None
    severity: Optional[IncidentSeverity] = None
    status: Optional[IncidentStatus] = None
    reported_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    summary: Optional[str] = None
    site_id: Optional[int] = None


class IncidentResponse(BaseModel):
    id: int
    title: str
    severity: IncidentSeverity
    status: IncidentStatus
    reported_at: datetime
    resolved_at: Optional[datetime]
    summary: Optional[str]
    site_id: int
    site_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardResponse(BaseModel):
    total_sites: int
    active_sites: int
    paused_sites: int
    closed_sites: int
    avg_safety_score: float
    equipment_operational: int
    equipment_maintenance: int
    equipment_offline: int
    open_incidents: int
    budget_total: float
    spent_total: float
    incident_trend: List[dict]
    equipment_status: List[dict]
    site_activity: List[dict]
    inspections_queue: List[dict]

from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import engine, get_db, Base
from config import settings
from seed import seed_database
import models
import schemas
from auth import (
    get_password_hash,
    create_access_token,
    authenticate_user,
    get_current_user
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_database()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Operational command API for construction field teams",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def log_activity(db: Session, user_id: int, action: str, entity_type: str, entity_name: str, details: str = None):
    activity = models.Activity(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_name=entity_name,
        details=details
    )
    db.add(activity)
    db.commit()


# ==================== AUTH ROUTES ====================

@app.post("/api/auth/register", response_model=schemas.Token)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    db_user = models.User(
        email=user.email,
        hashed_password=get_password_hash(user.password),
        full_name=user.full_name,
        company_name=user.company_name
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    access_token = create_access_token(data={"sub": str(db_user.id)})
    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/api/auth/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/api/auth/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    return current_user


# ==================== SITE ROUTES ====================

@app.get("/api/sites", response_model=List[schemas.SiteResponse])
def get_sites(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    sites = db.query(models.Site).filter(models.Site.owner_id == current_user.id).all()
    result = []
    for site in sites:
        equipment_count = db.query(models.Equipment).filter(models.Equipment.site_id == site.id).count()
        open_incidents = db.query(models.Incident).filter(
            models.Incident.site_id == site.id,
            models.Incident.status != models.IncidentStatus.RESOLVED
        ).count()
        result.append(schemas.SiteResponse(
            **site.__dict__,
            equipment_count=equipment_count,
            open_incidents=open_incidents
        ))
    return result


@app.post("/api/sites", response_model=schemas.SiteResponse)
def create_site(
    site: schemas.SiteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    payload = site.model_dump()
    if not payload.get("start_date"):
        payload["start_date"] = datetime.utcnow()
    db_site = models.Site(**payload, owner_id=current_user.id)
    db.add(db_site)
    db.commit()
    db.refresh(db_site)

    log_activity(db, current_user.id, "created", "site", site.name)

    return schemas.SiteResponse(**db_site.__dict__, equipment_count=0, open_incidents=0)


@app.get("/api/sites/{site_id}", response_model=schemas.SiteResponse)
def get_site(
    site_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    site = db.query(models.Site).filter(
        models.Site.id == site_id,
        models.Site.owner_id == current_user.id
    ).first()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")

    equipment_count = db.query(models.Equipment).filter(models.Equipment.site_id == site.id).count()
    open_incidents = db.query(models.Incident).filter(
        models.Incident.site_id == site.id,
        models.Incident.status != models.IncidentStatus.RESOLVED
    ).count()

    return schemas.SiteResponse(
        **site.__dict__,
        equipment_count=equipment_count,
        open_incidents=open_incidents
    )


@app.put("/api/sites/{site_id}", response_model=schemas.SiteResponse)
def update_site(
    site_id: int,
    site_update: schemas.SiteUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    site = db.query(models.Site).filter(
        models.Site.id == site_id,
        models.Site.owner_id == current_user.id
    ).first()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")

    for key, value in site_update.model_dump(exclude_unset=True).items():
        setattr(site, key, value)

    db.commit()
    db.refresh(site)

    log_activity(db, current_user.id, "updated", "site", site.name)

    equipment_count = db.query(models.Equipment).filter(models.Equipment.site_id == site.id).count()
    open_incidents = db.query(models.Incident).filter(
        models.Incident.site_id == site.id,
        models.Incident.status != models.IncidentStatus.RESOLVED
    ).count()

    return schemas.SiteResponse(
        **site.__dict__,
        equipment_count=equipment_count,
        open_incidents=open_incidents
    )


@app.delete("/api/sites/{site_id}")
def delete_site(
    site_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    site = db.query(models.Site).filter(
        models.Site.id == site_id,
        models.Site.owner_id == current_user.id
    ).first()
    if not site:
        raise HTTPException(status_code=404, detail="Site not found")

    db.delete(site)
    db.commit()
    return {"message": "Site deleted"}


# ==================== EQUIPMENT ROUTES ====================

@app.get("/api/equipment", response_model=List[schemas.EquipmentResponse])
def get_equipment(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    equipment_list = db.query(models.Equipment).filter(models.Equipment.owner_id == current_user.id).all()
    result = []
    for equipment in equipment_list:
        site_name = None
        if equipment.site_id:
            site = db.query(models.Site).filter(models.Site.id == equipment.site_id).first()
            site_name = site.name if site else None
        result.append(schemas.EquipmentResponse(**equipment.__dict__, site_name=site_name))
    return result


@app.post("/api/equipment", response_model=schemas.EquipmentResponse)
def create_equipment(
    equipment: schemas.EquipmentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_equipment = models.Equipment(**equipment.model_dump(), owner_id=current_user.id)
    db.add(db_equipment)
    db.commit()
    db.refresh(db_equipment)

    site_name = db.query(models.Site).filter(models.Site.id == db_equipment.site_id).first().name
    log_activity(db, current_user.id, "created", "equipment", equipment.name)

    return schemas.EquipmentResponse(**db_equipment.__dict__, site_name=site_name)


@app.put("/api/equipment/{equipment_id}", response_model=schemas.EquipmentResponse)
def update_equipment(
    equipment_id: int,
    equipment_update: schemas.EquipmentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    equipment = db.query(models.Equipment).filter(
        models.Equipment.id == equipment_id,
        models.Equipment.owner_id == current_user.id
    ).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    for key, value in equipment_update.model_dump(exclude_unset=True).items():
        setattr(equipment, key, value)

    db.commit()
    db.refresh(equipment)

    site_name = None
    if equipment.site_id:
        site = db.query(models.Site).filter(models.Site.id == equipment.site_id).first()
        site_name = site.name if site else None

    log_activity(db, current_user.id, "updated", "equipment", equipment.name)

    return schemas.EquipmentResponse(**equipment.__dict__, site_name=site_name)


@app.delete("/api/equipment/{equipment_id}")
def delete_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    equipment = db.query(models.Equipment).filter(
        models.Equipment.id == equipment_id,
        models.Equipment.owner_id == current_user.id
    ).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    db.delete(equipment)
    db.commit()
    return {"message": "Equipment deleted"}


# ==================== INSPECTION ROUTES ====================

@app.get("/api/inspections", response_model=List[schemas.InspectionResponse])
def get_inspections(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    inspections = db.query(models.Inspection).filter(models.Inspection.owner_id == current_user.id).all()
    result = []
    for inspection in inspections:
        site_name = None
        if inspection.site_id:
            site = db.query(models.Site).filter(models.Site.id == inspection.site_id).first()
            site_name = site.name if site else None
        result.append(schemas.InspectionResponse(**inspection.__dict__, site_name=site_name))
    return result


@app.post("/api/inspections", response_model=schemas.InspectionResponse)
def create_inspection(
    inspection: schemas.InspectionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    db_inspection = models.Inspection(**inspection.model_dump(), owner_id=current_user.id)
    db.add(db_inspection)
    db.commit()
    db.refresh(db_inspection)

    site_name = db.query(models.Site).filter(models.Site.id == db_inspection.site_id).first().name
    log_activity(db, current_user.id, "created", "inspection", inspection.title)

    return schemas.InspectionResponse(**db_inspection.__dict__, site_name=site_name)


@app.put("/api/inspections/{inspection_id}", response_model=schemas.InspectionResponse)
def update_inspection(
    inspection_id: int,
    inspection_update: schemas.InspectionUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    inspection = db.query(models.Inspection).filter(
        models.Inspection.id == inspection_id,
        models.Inspection.owner_id == current_user.id
    ).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    for key, value in inspection_update.model_dump(exclude_unset=True).items():
        setattr(inspection, key, value)

    db.commit()
    db.refresh(inspection)

    site_name = None
    if inspection.site_id:
        site = db.query(models.Site).filter(models.Site.id == inspection.site_id).first()
        site_name = site.name if site else None

    log_activity(db, current_user.id, "updated", "inspection", inspection.title)

    return schemas.InspectionResponse(**inspection.__dict__, site_name=site_name)


@app.delete("/api/inspections/{inspection_id}")
def delete_inspection(
    inspection_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    inspection = db.query(models.Inspection).filter(
        models.Inspection.id == inspection_id,
        models.Inspection.owner_id == current_user.id
    ).first()
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    db.delete(inspection)
    db.commit()
    return {"message": "Inspection deleted"}


# ==================== INCIDENT ROUTES ====================

@app.get("/api/incidents", response_model=List[schemas.IncidentResponse])
def get_incidents(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    incidents = db.query(models.Incident).filter(models.Incident.owner_id == current_user.id).all()
    result = []
    for incident in incidents:
        site_name = None
        if incident.site_id:
            site = db.query(models.Site).filter(models.Site.id == incident.site_id).first()
            site_name = site.name if site else None
        result.append(schemas.IncidentResponse(**incident.__dict__, site_name=site_name))
    return result


@app.post("/api/incidents", response_model=schemas.IncidentResponse)
def create_incident(
    incident: schemas.IncidentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    payload = incident.model_dump()
    if not payload.get("reported_at"):
        payload["reported_at"] = datetime.utcnow()
    db_incident = models.Incident(**payload, owner_id=current_user.id)
    db.add(db_incident)
    db.commit()
    db.refresh(db_incident)

    site_name = db.query(models.Site).filter(models.Site.id == db_incident.site_id).first().name
    log_activity(db, current_user.id, "created", "incident", incident.title)

    return schemas.IncidentResponse(**db_incident.__dict__, site_name=site_name)


@app.put("/api/incidents/{incident_id}", response_model=schemas.IncidentResponse)
def update_incident(
    incident_id: int,
    incident_update: schemas.IncidentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    incident = db.query(models.Incident).filter(
        models.Incident.id == incident_id,
        models.Incident.owner_id == current_user.id
    ).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    for key, value in incident_update.model_dump(exclude_unset=True).items():
        setattr(incident, key, value)

    db.commit()
    db.refresh(incident)

    site_name = None
    if incident.site_id:
        site = db.query(models.Site).filter(models.Site.id == incident.site_id).first()
        site_name = site.name if site else None

    log_activity(db, current_user.id, "updated", "incident", incident.title)

    return schemas.IncidentResponse(**incident.__dict__, site_name=site_name)


@app.delete("/api/incidents/{incident_id}")
def delete_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    incident = db.query(models.Incident).filter(
        models.Incident.id == incident_id,
        models.Incident.owner_id == current_user.id
    ).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    db.delete(incident)
    db.commit()
    return {"message": "Incident deleted"}


# ==================== DASHBOARD ROUTE ====================

@app.get("/api/dashboard", response_model=schemas.DashboardResponse)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    sites_query = db.query(models.Site).filter(models.Site.owner_id == current_user.id)
    equipment_query = db.query(models.Equipment).filter(models.Equipment.owner_id == current_user.id)
    incidents_query = db.query(models.Incident).filter(models.Incident.owner_id == current_user.id)
    inspections_query = db.query(models.Inspection).filter(models.Inspection.owner_id == current_user.id)

    total_sites = sites_query.count()
    active_sites = sites_query.filter(models.Site.status == models.SiteStatus.ACTIVE).count()
    paused_sites = sites_query.filter(models.Site.status == models.SiteStatus.PAUSED).count()
    closed_sites = sites_query.filter(models.Site.status == models.SiteStatus.CLOSED).count()

    safety_avg = db.query(func.avg(models.Site.safety_score)).filter(models.Site.owner_id == current_user.id).scalar() or 0

    equipment_operational = equipment_query.filter(models.Equipment.status == models.EquipmentStatus.OPERATIONAL).count()
    equipment_maintenance = equipment_query.filter(models.Equipment.status == models.EquipmentStatus.MAINTENANCE).count()
    equipment_offline = equipment_query.filter(models.Equipment.status == models.EquipmentStatus.OFFLINE).count()

    open_incidents = incidents_query.filter(models.Incident.status != models.IncidentStatus.RESOLVED).count()

    budget_total = db.query(func.sum(models.Site.budget)).filter(models.Site.owner_id == current_user.id).scalar() or 0
    spent_total = db.query(func.sum(models.Site.spent)).filter(models.Site.owner_id == current_user.id).scalar() or 0

    incident_trend = []
    now = datetime.now()
    for i in range(5, -1, -1):
        month_date = now - timedelta(days=30 * i)
        start = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end = (start + timedelta(days=32)).replace(day=1)
        count = incidents_query.filter(
            models.Incident.reported_at >= start,
            models.Incident.reported_at < end
        ).count()
        incident_trend.append({"month": start.strftime("%b"), "count": count})

    equipment_status = [
        {"name": "Operational", "value": equipment_operational},
        {"name": "Maintenance", "value": equipment_maintenance},
        {"name": "Offline", "value": equipment_offline},
    ]

    site_activity = []
    for site in sites_query.order_by(models.Site.safety_score.desc()).limit(4).all():
        progress = 0
        if site.budget > 0:
            progress = min(100, int((site.spent / site.budget) * 100))
        site_activity.append({
            "name": site.name,
            "status": site.status.value,
            "progress": progress,
            "safety": site.safety_score,
        })

    inspections_queue = []
    for inspection in inspections_query.order_by(models.Inspection.scheduled_for.asc()).limit(5).all():
        inspections_queue.append({
            "title": inspection.title,
            "site": inspection.site.name if inspection.site else "-",
            "status": inspection.status.value,
            "date": inspection.scheduled_for.isoformat() if inspection.scheduled_for else None,
        })

    return {
        "total_sites": total_sites,
        "active_sites": active_sites,
        "paused_sites": paused_sites,
        "closed_sites": closed_sites,
        "avg_safety_score": round(float(safety_avg), 1),
        "equipment_operational": equipment_operational,
        "equipment_maintenance": equipment_maintenance,
        "equipment_offline": equipment_offline,
        "open_incidents": open_incidents,
        "budget_total": budget_total,
        "spent_total": spent_total,
        "incident_trend": incident_trend,
        "equipment_status": equipment_status,
        "site_activity": site_activity,
        "inspections_queue": inspections_queue,
    }


@app.post("/api/seed")
def seed_data(current_user: models.User = Depends(get_current_user)):
    seed_database()
    return {"message": "Database seeded"}


@app.get("/api/health")
def health_check():
    return {"status": "ok"}

"""
Database seeder - Creates demo user and data on startup
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from auth import get_password_hash
import models

# Demo user credentials
DEMO_EMAIL = "demo@fieldops.io"
DEMO_PASSWORD = "demo123"
DEMO_NAME = "Rhea Castillo"
DEMO_COMPANY = "FieldOps Group"


def seed_database():
    """Seed database with demo data if empty"""

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        existing_user = db.query(models.User).filter(models.User.email == DEMO_EMAIL).first()
        if existing_user:
            return

        demo_user = models.User(
            email=DEMO_EMAIL,
            hashed_password=get_password_hash(DEMO_PASSWORD),
            full_name=DEMO_NAME,
            company_name=DEMO_COMPANY
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)

        sites_data = [
            {
                "name": "North Yard Expansion",
                "location": "Reno, NV",
                "status": models.SiteStatus.ACTIVE,
                "supervisor": "Jamal Reed",
                "crew_size": 42,
                "safety_score": 93,
                "budget": 720000,
                "spent": 410000,
                "start_date": datetime.now() - timedelta(days=62),
                "target_end_date": datetime.now() + timedelta(days=48),
            },
            {
                "name": "Harborline Retrofit",
                "location": "Tacoma, WA",
                "status": models.SiteStatus.ACTIVE,
                "supervisor": "Ava Nguyen",
                "crew_size": 30,
                "safety_score": 88,
                "budget": 540000,
                "spent": 290000,
                "start_date": datetime.now() - timedelta(days=38),
                "target_end_date": datetime.now() + timedelta(days=72),
            },
            {
                "name": "Mesa Utilities Trench",
                "location": "Mesa, AZ",
                "status": models.SiteStatus.PAUSED,
                "supervisor": "Leo Finch",
                "crew_size": 18,
                "safety_score": 82,
                "budget": 310000,
                "spent": 210000,
                "start_date": datetime.now() - timedelta(days=90),
                "target_end_date": datetime.now() + timedelta(days=30),
            },
            {
                "name": "Downtown Loop",
                "location": "Kansas City, MO",
                "status": models.SiteStatus.ACTIVE,
                "supervisor": "Mara Okoro",
                "crew_size": 55,
                "safety_score": 96,
                "budget": 820000,
                "spent": 470000,
                "start_date": datetime.now() - timedelta(days=75),
                "target_end_date": datetime.now() + timedelta(days=95),
            },
            {
                "name": "Portside Bridge",
                "location": "Savannah, GA",
                "status": models.SiteStatus.CLOSED,
                "supervisor": "Noah Patel",
                "crew_size": 0,
                "safety_score": 91,
                "budget": 460000,
                "spent": 458000,
                "start_date": datetime.now() - timedelta(days=210),
                "target_end_date": datetime.now() - timedelta(days=14),
            },
        ]

        created_sites = []
        for site_data in sites_data:
            site = models.Site(**site_data, owner_id=demo_user.id)
            db.add(site)
            db.commit()
            db.refresh(site)
            created_sites.append(site)

        equipment_data = [
            {
                "name": "CAT 320 Excavator",
                "category": "Excavation",
                "status": models.EquipmentStatus.OPERATIONAL,
                "serial_number": "CAT-320-7712",
                "last_service": datetime.now() - timedelta(days=21),
                "next_service": datetime.now() + timedelta(days=45),
                "utilization": 76,
                "site_id": created_sites[0].id,
            },
            {
                "name": "Liebherr Tower Crane",
                "category": "Lifting",
                "status": models.EquipmentStatus.MAINTENANCE,
                "serial_number": "LBR-880-009",
                "last_service": datetime.now() - timedelta(days=2),
                "next_service": datetime.now() + timedelta(days=60),
                "utilization": 64,
                "site_id": created_sites[0].id,
            },
            {
                "name": "Komatsu Dozer D65",
                "category": "Earthmoving",
                "status": models.EquipmentStatus.OPERATIONAL,
                "serial_number": "KMT-D65-430",
                "last_service": datetime.now() - timedelta(days=18),
                "next_service": datetime.now() + timedelta(days=40),
                "utilization": 58,
                "site_id": created_sites[1].id,
            },
            {
                "name": "Genie Boom Lift",
                "category": "Access",
                "status": models.EquipmentStatus.OFFLINE,
                "serial_number": "GEN-BL-214",
                "last_service": datetime.now() - timedelta(days=90),
                "next_service": datetime.now() + timedelta(days=5),
                "utilization": 22,
                "site_id": created_sites[2].id,
            },
            {
                "name": "Volvo Dump Truck",
                "category": "Hauling",
                "status": models.EquipmentStatus.OPERATIONAL,
                "serial_number": "VLV-DT-901",
                "last_service": datetime.now() - timedelta(days=11),
                "next_service": datetime.now() + timedelta(days=52),
                "utilization": 83,
                "site_id": created_sites[3].id,
            },
            {
                "name": "Wacker Neuson Roller",
                "category": "Compaction",
                "status": models.EquipmentStatus.OPERATIONAL,
                "serial_number": "WKR-RO-115",
                "last_service": datetime.now() - timedelta(days=24),
                "next_service": datetime.now() + timedelta(days=36),
                "utilization": 69,
                "site_id": created_sites[3].id,
            },
        ]

        for equipment in equipment_data:
            db.add(models.Equipment(**equipment, owner_id=demo_user.id))

        inspections_data = [
            {
                "title": "Scaffold Safety Sweep",
                "inspector": "Olivia Stone",
                "status": models.InspectionStatus.SCHEDULED,
                "scheduled_for": datetime.now() + timedelta(days=3),
                "notes": "Focus on perimeter scaffold anchors.",
                "site_id": created_sites[0].id,
            },
            {
                "title": "Crane Load Test",
                "inspector": "Sergio Alvarez",
                "status": models.InspectionStatus.IN_PROGRESS,
                "scheduled_for": datetime.now() - timedelta(days=1),
                "notes": "Awaiting third-party cert sign-off.",
                "site_id": created_sites[0].id,
            },
            {
                "title": "Trench Compliance",
                "inspector": "Isha Menon",
                "status": models.InspectionStatus.PASSED,
                "scheduled_for": datetime.now() - timedelta(days=5),
                "completed_at": datetime.now() - timedelta(days=4),
                "notes": "All shoring meets OSHA depth spec.",
                "site_id": created_sites[2].id,
            },
            {
                "title": "Night Shift Lighting",
                "inspector": "Mika Reid",
                "status": models.InspectionStatus.SCHEDULED,
                "scheduled_for": datetime.now() + timedelta(days=7),
                "notes": "Coordinate with power grid cutover.",
                "site_id": created_sites[3].id,
            },
        ]

        for inspection in inspections_data:
            db.add(models.Inspection(**inspection, owner_id=demo_user.id))

        incidents_data = [
            {
                "title": "Forklift Near Miss",
                "severity": models.IncidentSeverity.MEDIUM,
                "status": models.IncidentStatus.INVESTIGATING,
                "reported_at": datetime.now() - timedelta(days=2),
                "summary": "Operator reported a blind-spot near collision in loading lane.",
                "site_id": created_sites[1].id,
            },
            {
                "title": "Concrete Spill",
                "severity": models.IncidentSeverity.LOW,
                "status": models.IncidentStatus.OPEN,
                "reported_at": datetime.now() - timedelta(days=1),
                "summary": "Cleanup crew dispatched, awaiting disposal manifest.",
                "site_id": created_sites[0].id,
            },
            {
                "title": "Unauthorized Entry",
                "severity": models.IncidentSeverity.HIGH,
                "status": models.IncidentStatus.OPEN,
                "reported_at": datetime.now() - timedelta(days=3),
                "summary": "Security flagged a perimeter breach at gate 4.",
                "site_id": created_sites[3].id,
            },
        ]

        for incident in incidents_data:
            db.add(models.Incident(**incident, owner_id=demo_user.id))

        db.commit()
    finally:
        db.close()

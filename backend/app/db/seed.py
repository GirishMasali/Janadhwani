import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))

from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.core.security import get_password_hash
from backend.app.models.user import User
from backend.app.models.department import Department, Category
from backend.app.models.location import Location

DEPARTMENTS_DATA = [
    {
        "code": "water_supply",
        "name_en": "Water Supply & Sewerage",
        "name_kn": "ಜಲಮಂಡಳಿ ಮತ್ತು ಒಳಚರಂಡಿ",
        "description_en": "Drinking water supply, pipeline networks, and sewage drainage infrastructure.",
        "categories": [
            {"code": "no_supply", "name_en": "No Water Supply", "name_kn": "ನೀರು ಸರಬರಾಜು ಇಲ್ಲ", "description_en": "Total stoppage of drinking or domestic water supply."},
            {"code": "pipeline_leakage", "name_en": "Pipeline Leakage", "name_kn": "ಪೈಪ್‌ಲೈನ್ ಸೋರಿಕೆ", "description_en": "Burst or leaking water main pipe."},
            {"code": "contamination", "name_en": "Water Contamination", "name_kn": "ಕಲುಷಿತ ನೀರು", "description_en": "Dirty, discolored, or foul-smelling tap water."},
            {"code": "low_pressure", "name_en": "Low Water Pressure", "name_kn": "ಕಡಿಮೆ ನೀರಿನ ಒತ್ತಡ", "description_en": "Insufficient water pressure reaching households."},
        ]
    },
    {
        "code": "electricity",
        "name_en": "Electricity & Power Supply",
        "name_kn": "ವಿದ್ಯುತ್ ಸರಬರಾಜು",
        "description_en": "Power distribution, transformer units, power interruptions, and meter faults.",
        "categories": [
            {"code": "power_outage", "name_en": "Power Outage", "name_kn": "ವಿದ್ಯುತ್ ಕಡಿತ", "description_en": "Unannounced or prolonged power blackout."},
            {"code": "transformer_issue", "name_en": "Transformer Failure", "name_kn": "ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ದೋಷ", "description_en": "Sparks, fire risk, or burned out local transformer."},
            {"code": "meter_issue", "name_en": "Meter Fault", "name_kn": "ವಿದ್ಯುತ್ ಮೀಟರ್ ದೋಷ", "description_en": "Faulty, fast running, or disconnected electric meter."},
        ]
    },
    {
        "code": "roads",
        "name_en": "Roads & Infrastructure",
        "name_kn": "ರಸ್ತೆಗಳು ಮತ್ತು ಮೂಲಸೌಕರ್ಯ",
        "description_en": "City roads, arterial thoroughfares, footpaths, bridges, and storm water drains.",
        "categories": [
            {"code": "pothole", "name_en": "Pothole Repair", "name_kn": "ಗುಂಡಿ ಬಿದ್ದ ರಸ್ತೆ", "description_en": "Dangerous road potholes causing traffic hazard or vehicle damage."},
            {"code": "damaged_road", "name_en": "Damaged Road Surface", "name_kn": "ಹಾಳಾದ ರಸ್ತೆ", "description_en": "Unpaved, broken, or heavily degraded street asphalt."},
            {"code": "road_blockage", "name_en": "Road Obstruction", "name_kn": "ರಸ್ತೆ ತಡೆ", "description_en": "Fallen trees, debris, or unauthorized construction blocking traffic."},
            {"code": "drainage_issue", "name_en": "Roadside Drainage Issue", "name_kn": "ರಸ್ತೆ ಬದಿಯ ಚರಂಡಿ ಸಮಸ್ಯೆ", "description_en": "Clogged roadside storm drains causing waterlogging."},
        ]
    },
    {
        "code": "sanitation",
        "name_en": "Sanitation & Solid Waste Management",
        "name_kn": "ನೈರ್ಮಲ್ಯ ಮತ್ತು ತ್ಯಾಜ್ಯ ವಿಲೇವಾರಿ",
        "description_en": "Garbage disposal, door-to-door collection, public toilets, and open dumping.",
        "categories": [
            {"code": "garbage_accumulation", "name_en": "Garbage Accumulation", "name_kn": "ಕಸದ ರಾಶಿ", "description_en": "Piled-up trash and refuse causing public health hazard."},
            {"code": "waste_collection_problem", "name_en": "Waste Collection Failure", "name_kn": "ಕಸ ಸಂಗ್ರಹಣೆ ಸಮಸ್ಯೆ", "description_en": "Missed municipal garbage truck or door-to-door collection."},
            {"code": "public_toilet_issue", "name_en": "Public Toilet Maintenance", "name_kn": "ಸಾರ್ವಜನಿಕ ಶೌಚಾಲಯ ಸಮಸ್ಯೆ", "description_en": "Uncleaned or dysfunctional public conveniences."},
            {"code": "sewage_problem", "name_en": "Sewage Overflow", "name_kn": "ಒಳಚರಂಡಿ ಉಕ್ಕಿ ಹರಿಯುವುದು", "description_en": "Open sewage manhole overflow on roads or pathways."},
        ]
    },
    {
        "code": "street_lights",
        "name_en": "Street Lighting",
        "name_kn": "ಬೀದಿ ದೀಪಗಳು",
        "description_en": "Illumination along public roads, junctions, alleys, and parks.",
        "categories": [
            {"code": "light_not_working", "name_en": "Street Light Not Working", "name_kn": "ಬೀದಿ ದೀಪ ಬೆಳಗುತ್ತಿಲ್ಲ", "description_en": "Single street lamp not lighting up after dusk."},
            {"code": "multiple_lights_not_working", "name_en": "Multiple Street Lights Out", "name_kn": "ಹಲವು ಬೀದಿ ದೀಪಗಳು ಕೆಟ್ಟಿವೆ", "description_en": "Entire street or block plunged into darkness."},
            {"code": "damaged_pole", "name_en": "Damaged Lamp Post", "name_kn": "ಹಾನಿಗೊಳಗಾದ ವಿದ್ಯುತ್ ಕಂಬ", "description_en": "Tilted, fallen, or exposed-wiring lighting pole."},
            {"code": "poor_illumination", "name_en": "Poor Illumination", "name_kn": "ಕಡಿಮೆ ಬೆಳಕು", "description_en": "Dim or obscured lighting creating safety concerns."},
        ]
    },
    {
        "code": "public_transport",
        "name_en": "Public Transport & Bus Services",
        "name_kn": "ಸಾರ್ವಜನಿಕ ಸಾರಿಗೆ",
        "description_en": "City buses, bus stops, routes, timetables, and passenger facilities.",
        "categories": [
            {"code": "bus_delay", "name_en": "Bus Delay", "name_kn": "ಬಸ್ ವಿಳಂಬ", "description_en": "Severe delays and irregular bus timing on route."},
            {"code": "bus_availability", "name_en": "Bus Shortage", "name_kn": "ಬಸ್ ಕೊರತೆ", "description_en": "Inadequate frequency or skipped trips during peak hours."},
            {"code": "bus_stop_issue", "name_en": "Bus Shelter Issue", "name_kn": "ಬಸ್ ನಿಲ್ದಾಣದ ಸಮಸ್ಯೆ", "description_en": "Broken seating, damaged roof, or missing bus stop signage."},
            {"code": "overcrowding", "name_en": "Bus Overcrowding", "name_kn": "ಬಸ್‌ನಲ್ಲಿ ಅತಿಯಾದ ದಟ್ಟಣೆ", "description_en": "Dangerous passenger crowding on specific routes."},
        ]
    },
    {
        "code": "other",
        "name_en": "Other Civic Matters",
        "name_kn": "ಇತರ ಸಾರ್ವಜನಿಕ ಸಮಸ್ಯೆಗಳು",
        "description_en": "General civic grievances outside defined departments.",
        "categories": [
            {"code": "general_complaint", "name_en": "General Civic Grievance", "name_kn": "ಸಾಮಾನ್ಯ ನಾಗರಿಕ ದೂರು", "description_en": "Miscellaneous municipal matter requiring review."},
        ]
    }
]

LOCATIONS_DATA = [
    {"area_name_en": "Jayanagar", "area_name_kn": "ಜಯನಗರ", "ward_number": "153", "city": "Bengaluru", "latitude": 12.9250, "longitude": 77.5938},
    {"area_name_en": "Malleshwaram", "area_name_kn": "ಮಲ್ಲೇಶ್ವರಂ", "ward_number": "65", "city": "Bengaluru", "latitude": 12.9982, "longitude": 77.5703},
    {"area_name_en": "Indiranagar", "area_name_kn": "ಇಂದಿರಾನಗರ", "ward_number": "82", "city": "Bengaluru", "latitude": 12.9784, "longitude": 77.6408},
    {"area_name_en": "Rajajinagar", "area_name_kn": "ರಾಜಾಜಿನಗರ", "ward_number": "98", "city": "Bengaluru", "latitude": 12.9915, "longitude": 77.5525},
    {"area_name_en": "Koramangala", "area_name_kn": "ಕೋರಮಂಗಲ", "ward_number": "151", "city": "Bengaluru", "latitude": 12.9352, "longitude": 77.6245},
    {"area_name_en": "Hebbal", "area_name_kn": "ಹೆಬ್ಬಾಳ", "ward_number": "21", "city": "Bengaluru", "latitude": 13.0358, "longitude": 77.5970},
    {"area_name_en": "Whitefield", "area_name_kn": "ವೈಟ್‌ಫೀಲ್ಡ್", "ward_number": "84", "city": "Bengaluru", "latitude": 12.9698, "longitude": 77.7500},
]


def seed_database(session: Session) -> dict:
    """Populates initial departments, categories, locations, and admin user."""
    results = {"departments": 0, "categories": 0, "locations": 0, "users": 0}

    # 1. Seed Departments & Categories
    for dept_data in DEPARTMENTS_DATA:
        dept = session.query(Department).filter_by(code=dept_data["code"]).first()
        if not dept:
            dept = Department(
                code=dept_data["code"],
                name_en=dept_data["name_en"],
                name_kn=dept_data["name_kn"],
                description_en=dept_data["description_en"],
                is_active=True
            )
            session.add(dept)
            session.flush()
            results["departments"] += 1

        for cat_data in dept_data["categories"]:
            cat = session.query(Category).filter_by(department_id=dept.id, code=cat_data["code"]).first()
            if not cat:
                cat = Category(
                    department_id=dept.id,
                    code=cat_data["code"],
                    name_en=cat_data["name_en"],
                    name_kn=cat_data["name_kn"],
                    description_en=cat_data["description_en"],
                    is_active=True
                )
                session.add(cat)
                results["categories"] += 1

    # 2. Seed Locations
    for loc_data in LOCATIONS_DATA:
        loc = session.query(Location).filter_by(area_name_en=loc_data["area_name_en"]).first()
        if not loc:
            loc = Location(
                area_name_en=loc_data["area_name_en"],
                area_name_kn=loc_data["area_name_kn"],
                ward_number=loc_data["ward_number"],
                city=loc_data["city"],
                latitude=loc_data["latitude"],
                longitude=loc_data["longitude"]
            )
            session.add(loc)
            results["locations"] += 1

    # 3. Seed Default Administrator User
    admin_user = session.query(User).filter_by(username=settings.ADMIN_DEFAULT_USERNAME).first()
    if not admin_user:
        hashed_pw = get_password_hash(settings.ADMIN_DEFAULT_PASSWORD)
        admin_user = User(
            username=settings.ADMIN_DEFAULT_USERNAME,
            email="admin@janadhwani.karnataka.gov.in",
            hashed_password=hashed_pw,
            full_name="Janadhwani System Administrator",
            role="admin",
            is_active=True
        )
        session.add(admin_user)
        results["users"] += 1

    session.commit()
    return results


if __name__ == "__main__":
    from backend.app.db.session import SyncSessionLocal, sync_engine
    from backend.app.db.base import Base

    print("Creating all database tables...")
    Base.metadata.create_all(bind=sync_engine)
    print("Seeding database...")
    with SyncSessionLocal() as session:
        counts = seed_database(session)
        print(f"Database seeded successfully: {counts}")

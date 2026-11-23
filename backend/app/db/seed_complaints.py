import asyncio
import os
import sys
import pandas as pd
from sqlalchemy import select, func

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))

from backend.app.db.session import AsyncSessionLocal, SyncSessionLocal
from backend.app.db.seed import seed_database
from backend.app.models.complaint import Complaint
from backend.app.schemas.complaint import ComplaintCreate
from backend.app.services.complaint_service import ComplaintService


async def seed_real_complaints(sample_size_per_dept: int = 4, force: bool = False):
    """
    Populates janadhwani_dev.db with genuine Kannada civic grievances
    from data/processed/kannada_grievances_clean.csv through the real AI pipeline.
    """
    # 1. Ensure reference tables (departments, categories, locations) are seeded
    with SyncSessionLocal() as sync_sess:
        seed_database(sync_sess)

    async with AsyncSessionLocal() as session:
        existing_count = await session.scalar(select(func.count(Complaint.id))) or 0
        if existing_count > 0 and not force:
            print(f"[INFO] Database already contains {existing_count} complaints. Use force=True to add more.")
            return existing_count

        dataset_path = os.path.join(
            os.path.dirname(__file__), "../../../data/processed/kannada_grievances_clean.csv"
        )
        if not os.path.exists(dataset_path):
            print(f"[ERROR] Clean dataset not found at {dataset_path}")
            return 0

        df = pd.read_csv(dataset_path)
        print(f"[INFO] Loaded {len(df)} authentic Kannada complaints from {dataset_path}")

        # Pick balanced sample across departments
        sampled_records = []
        for dept in df["department"].unique():
            if dept == "other":
                continue
            dept_df = df[df["department"] == dept]
            sample = dept_df.head(sample_size_per_dept)
            sampled_records.extend(sample.to_dict("records"))

        print(f"[INFO] Processing {len(sampled_records)} complaints through real AI pipeline...")

        created_count = 0
        for idx, row in enumerate(sampled_records, 1):
            text = str(row.get("text", "")).strip()
            loc = str(row.get("location", "Bengaluru"))
            ward_name = f"Ward {100 + (idx * 7) % 98} - {loc}"
            
            payload = ComplaintCreate(
                complaint_text=text,
                language="kn",
                area=loc,
                ward=ward_name,
                address=f"Near {loc} Main Road, Bengaluru",
                citizen_name=f"ನಾಗರಿಕ {idx}",
                citizen_contact=f"98800{idx:05d}"
            )

            try:
                res = await ComplaintService.create_complaint(session, payload)
                created_count += 1
                print(f"  [{idx}/{len(sampled_records)}] Created {res.id[:8]}... | Dept: {res.department_code} | Urgency: {res.urgency} | Ward: {loc}")
            except Exception as e:
                print(f"  [ERROR] Failed to insert complaint #{idx}: {e}")

        total_now = await session.scalar(select(func.count(Complaint.id))) or 0
        print(f"\n[SUCCESS] Seeded {created_count} real complaints! Total in DB: {total_now}")
        return total_now


if __name__ == "__main__":
    force_flag = "--force" in sys.argv
    asyncio.run(seed_real_complaints(sample_size_per_dept=4, force=force_flag))

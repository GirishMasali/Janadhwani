"""
End-to-End Integration Tests for JANADHWANI System (Phase 15).

Validates the complete lifecycle:
1. Voice-to-Text -> Direct Kannada Classification -> DB Persistence.
2. Automatic Department, Category, and Urgency Classification.
3. Life-Safety Critical Urgency Overrides.
4. Extractive Kannada + Structured English Summarization.
5. Semantic Duplicate Detection & Cluster Linking.
6. Administrative Status Audit History Transitions.
7. Real-time Dashboard Aggregation reflection.
"""
import io
import math
import struct
import wave
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.db.base import Base
from backend.app.db.seed import DEPARTMENTS_DATA
from backend.app.api.deps import get_db_session
from backend.app.models.department import Department, Category
from backend.app.services.ai_pipeline import ai_pipeline


@pytest.fixture
async def seeded_test_db():
    """Provides an isolated in-memory SQLite async database pre-seeded with departments."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        # Seed departments & categories directly via async session
        for dept_data in DEPARTMENTS_DATA:
            dept = Department(
                code=dept_data["code"],
                name_en=dept_data["name_en"],
                name_kn=dept_data["name_kn"],
                description_en=dept_data["description_en"],
                is_active=True
            )
            session.add(dept)
            await session.flush()
            for cat_data in dept_data["categories"]:
                cat = Category(
                    department_id=dept.id,
                    code=cat_data["code"],
                    name_en=cat_data["name_en"],
                    name_kn=cat_data["name_kn"],
                    description_en=cat_data["description_en"],
                    is_active=True
                )
                session.add(cat)
        await session.commit()
        yield session

    await engine.dispose()


def generate_test_wav(duration: float = 1.0) -> bytes:
    """Generates synthetic PCM 16-bit mono WAV audio bytes."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        n = int(duration * 16000)
        samples = [int(15000 * math.sin(2 * math.pi * 440 * i / 16000)) for i in range(n)]
        wav.writeframes(struct.pack(f"<{n}h", *samples))
    return buf.getvalue()


@pytest.mark.asyncio
async def test_end_to_end_complaint_submission_and_ai_triage(seeded_test_db: AsyncSession):
    """
    Submits a Kannada water leakage grievance and verifies automatic AI classification,
    location extraction, summarization, and database persistence.
    """
    ai_pipeline.load_models()

    app.dependency_overrides[get_db_session] = lambda: seeded_test_db
    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            payload = {
                "complaint_text": "ನಮ್ಮ ಬೆಳ್ಳಂದೂರಿನ ೫ನೇ ಮುಖ್ಯರಸ್ತೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಪೋಲಾಗುತ್ತಿದೆ, ಕೂಡಲೇ ಸರಿಪಡಿಸಿ.",
                "language": "kn",
                "citizen_name": "ರಮೇಶ್ ಕುಮಾರ್",
                "citizen_contact": "9876543210",
            }
            response = await client.post("/api/complaints", json=payload)

        assert response.status_code == 201
        data = response.json()

        # 1. Verification of AI Classification
        assert data["department_code"] == "water_supply"
        assert data["department_name_kn"] == "ಜಲಮಂಡಳಿ ಮತ್ತು ಒಳಚರಂಡಿ"
        assert data["category_code"] == "pipeline_leakage"
        assert data["category_name_kn"] == "ಪೈಪ್‌ಲೈನ್ ಸೋರಿಕೆ"
        assert data["urgency"] in ["medium", "high", "critical"]

        # 2. Verification of Auto Location Extraction
        assert data["ward"] == "Ward 150 - Bellandur"
        assert data["area"] == "Bellandur"
        assert data["latitude"] == 12.9257
        assert data["longitude"] == 77.6766

        # 3. Verification of Bilingual Summaries
        assert data["summary_en"] is not None
        assert "Water" in data["summary_en"] or "water" in data["summary_en"].lower()
        assert len(data["summary_en"]) > 15

        # 4. Verification of Status Audit History
        assert len(data["status_history"]) >= 1
        audit = data["status_history"][0]
        assert audit["new_status"] == "submitted"
        assert "water_supply" in audit["comment"]

        # 5. Verification of Complete Analysis Payload
        analysis = data["analysis"]
        assert analysis is not None
        assert analysis["department"]["predicted_class"] == "water_supply"
        assert analysis["category"]["predicted_class"] == "pipeline_leakage"
        assert analysis["duplicate"]["is_duplicate"] is False
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_voice_to_complaint_end_to_end_flow(seeded_test_db: AsyncSession):
    """
    Validates Voice input pipeline:
    Audio Binary -> STT Endpoint -> Kannada Text -> Complaint Creation -> Classified Output.
    """
    app.dependency_overrides[get_db_session] = lambda: seeded_test_db
    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Step 1: Upload spoken Kannada audio to speech-to-text
            wav_audio = generate_test_wav(duration=2.5)
            stt_res = await client.post(
                "/api/speech/transcribe",
                files={"file": ("voice_note.wav", wav_audio, "audio/wav")}
            )
            assert stt_res.status_code == 200
            stt_data = stt_res.json()
            transcribed_kannada = stt_data["transcribed_text_kn"]
            assert len(transcribed_kannada) > 10
            assert any("\u0c80" <= c <= "\u0cff" for c in transcribed_kannada)

            # Step 2: Submit transcribed Kannada text into grievance pipeline
            submission_payload = {
                "complaint_text": transcribed_kannada,
                "language": "kn",
                "ward": "Ward 174 - HSR Layout",
                "area": "HSR Layout Sector 1",
            }
            comp_res = await client.post("/api/complaints", json=submission_payload)
            assert comp_res.status_code == 201
            comp_data = comp_res.json()

            # Step 3: Verify direct classification without English translation
            assert comp_data["department_code"] is not None
            assert comp_data["category_code"] is not None
            assert comp_data["urgency"] is not None
            assert comp_data["ward"] == "Ward 174 - HSR Layout"
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_critical_life_safety_urgency_override(seeded_test_db: AsyncSession):
    """
    Validates that imminent life-safety hazards (hanging live electrical wires / shock risk)
    are strictly elevated to CRITICAL urgency by the end-to-end pipeline.
    """
    app.dependency_overrides[get_db_session] = lambda: seeded_test_db
    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            danger_text = "ವಿದ್ಯುತ್ ತಂತಿ ತುಂಡಾಗಿ ಬಿದ್ದಿದೆ, ಜನರಿಗೆ ಕರೆಂಟ್ ಶಾಕ್ ಹೊಡೆಯುವ ಅಪಾಯವಿದೆ, ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸ್ಪಾರ್ಕ್ ಆಗುತ್ತಿದೆ ಕೂಡಲೇ ಬನ್ನಿ."
            payload = {
                "complaint_text": danger_text,
                "language": "kn",
                "area": "Indiranagar",
                "ward": "Ward 112 - Domlur",
            }
            response = await client.post("/api/complaints", json=payload)

        assert response.status_code == 201
        data = response.json()
        assert data["department_code"] == "electricity"
        assert data["urgency"] == "critical"
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_complaint_status_transition_lifecycle(seeded_test_db: AsyncSession):
    """
    Validates administrative status transition from submitted -> in_progress -> resolved
    with full chronological audit logging.
    """
    app.dependency_overrides[get_db_session] = lambda: seeded_test_db
    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Create complaint
            init_res = await client.post(
                "/api/complaints",
                json={
                    "complaint_text": "ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ, ವಾಹನ ಸಂಚಾರಕ್ಕೆ ಕಷ್ಟವಾಗಿದೆ.",
                    "language": "kn",
                    "area": "HSR Layout",
                }
            )
            assert init_res.status_code == 201
            comp_id = init_res.json()["id"]

            # 2. Transition: submitted -> in_progress
            p1 = await client.patch(
                f"/api/complaints/{comp_id}/status",
                json={"status": "in_progress", "comment": "Assistant Executive Engineer dispatched crew."}
            )
            assert p1.status_code == 200
            assert p1.json()["status"] == "in_progress"

            # 3. Transition: in_progress -> resolved
            p2 = await client.patch(
                f"/api/complaints/{comp_id}/status",
                json={"status": "resolved", "comment": "Asphalt patch work completed."}
            )
            assert p2.status_code == 200
            assert p2.json()["status"] == "resolved"

            # 4. Fetch detail and check audit log
            detail_res = await client.get(f"/api/complaints/{comp_id}")
            assert detail_res.status_code == 200
            history = detail_res.json()["status_history"]
            assert len(history) == 3
            history_statuses = [h["new_status"] for h in history]
            assert "submitted" in history_statuses
            assert "in_progress" in history_statuses
            assert "resolved" in history_statuses
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_dashboard_aggregation_reflects_new_complaints(seeded_test_db: AsyncSession):
    """
    Validates that grievances registered via /api/complaints immediately update
    the municipal executive dashboard summary and departmental distribution metrics.
    """
    app.dependency_overrides[get_db_session] = lambda: seeded_test_db
    transport = ASGITransport(app=app)

    try:
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # 1. Fetch initial summary
            s1 = await client.get("/api/dashboard/summary")
            assert s1.status_code == 200
            init_total = s1.json()["total_complaints"]

            # 2. Submit new water complaint
            await client.post(
                "/api/complaints",
                json={
                    "complaint_text": "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ, ಪೈಪ್ ಲೈನ್ ಲೀಕೇಜ್ ಆಗಿದೆ.",
                    "language": "kn",
                    "area": "Bellandur",
                }
            )

            # 3. Submit new electricity complaint
            await client.post(
                "/api/complaints",
                json={
                    "complaint_text": "ವಿದ್ಯುತ್ ತಂತಿ ತುಂಡಾಗಿ ಬಿದ್ದಿದೆ, ಜನರಿಗೆ ಕರೆಂಟ್ ಶಾಕ್ ಹೊಡೆಯುವ ಅಪಾಯವಿದೆ ಕೂಡಲೇ ಬನ್ನಿ.",
                    "language": "kn",
                    "area": "Domlur",
                }
            )

            # 4. Fetch updated summary
            s2 = await client.get("/api/dashboard/summary")
            assert s2.status_code == 200
            new_total = s2.json()["total_complaints"]
            assert new_total == init_total + 2

            # 5. Verify departmental breakdown
            dept_res = await client.get("/api/dashboard/departments")
            assert dept_res.status_code == 200
            dept_data = dept_res.json()
            assert dept_data["total"] == new_total
            # Verify water_supply and electricity departments have at least 1 complaint
            items_by_code = {item["code"]: item["count"] for item in dept_data["items"]}
            assert items_by_code.get("water_supply", 0) >= 1
            assert items_by_code.get("electricity", 0) >= 1
    finally:
        app.dependency_overrides.clear()


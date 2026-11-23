import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.db.base import Base
from backend.app.models.complaint import Complaint
from backend.app.nlp.preprocessing.location_extractor import kannada_location_extractor
from backend.app.services.location_service import LocationService
from backend.app.services.complaint_service import ComplaintService
from backend.app.schemas.complaint import ComplaintCreate


@pytest.fixture
async def async_db():
    """Provides an isolated in-memory SQLite async database session for location tests."""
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
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_kannada_location_extraction_gazetteer():
    """Validates entity extraction of Bengaluru wards from Kannada grievance texts."""
    # Bellandur text
    t1 = "ನಮ್ಮ ಬೆಳ್ಳಂದೂರಿನ ೫ನೇ ಮುಖ್ಯರಸ್ತೆಯಲ್ಲಿ ಕಳೆದ ನಾಲ್ಕು ದಿನಗಳಿಂದ ನೀರು ಬರುತ್ತಿಲ್ಲ."
    loc1 = kannada_location_extractor.extract_from_text(t1)
    assert loc1 is not None
    assert loc1.ward_number == "150"
    assert loc1.area_en == "Bellandur"
    assert loc1.latitude == 12.9257
    assert loc1.longitude == 77.6766

    # HSR Layout text
    t2 = "ಎಚ್‌ಎಸ್‌ಆರ್ ಲೇಔಟ್‌ನಲ್ಲಿ ರಸ್ತೆಯಲ್ಲಿ ದೊಡ್ಡ ಗುಂಡಿಗಳು ಬಿದ್ದಿವೆ, ವಾಹನ ಸವಾರರಿಗೆ ಅಪಘಾತವಾಗುತ್ತಿದೆ."
    loc2 = kannada_location_extractor.extract_from_text(t2)
    assert loc2 is not None
    assert loc2.ward_number == "174"
    assert loc2.area_en == "HSR Layout"

    # Domlur text
    t3 = "ದೊಮ್ಮಲೂರು ಫ್ಲೈಓವರ್ ಹತ್ತಿರ ಕಸದ ರಾಶಿ ಬಿದ್ದಿದ್ದು ದುರ್ನಾತ ಬೀರುತ್ತಿದೆ."
    loc3 = kannada_location_extractor.extract_from_text(t3)
    assert loc3 is not None
    assert loc3.ward_number == "112"
    assert loc3.area_en == "Domlur"

    # Explicit coordinates
    t4 = "ಸ್ಥಳ ನಿರ್ದೇಶಾಂಕ: 12.9352, 77.6245 ಇಲ್ಲಿ ಟ್ರಾನ್ಸ್‌ಫಾರ್ಮರ್ ಸುಟ್ಟು ಹೋಗಿದೆ."
    loc4 = kannada_location_extractor.extract_from_text(t4)
    assert loc4 is not None
    assert loc4.latitude == 12.9352
    assert loc4.longitude == 77.6245


@pytest.mark.asyncio
async def test_ward_hotspots_aggregation_and_severity(async_db: AsyncSession):
    """Verifies spatial density calculation and Hotspot Severity Index."""
    # Seed 3 complaints in Bellandur (including 1 critical)
    c1 = Complaint(
        id="test-loc-1",
        complaint_text="ಬೆಳ್ಳಂದೂರಿನಲ್ಲಿ ನೀರು ಇಲ್ಲ",
        language="kn",
        ward="Ward 150 - Bellandur",
        area="Bellandur",
        urgency="critical",
        status="in_progress",
    )
    c2 = Complaint(
        id="test-loc-2",
        complaint_text="ಬೆಳ್ಳಂದೂರು ಪೈಪ್ ಒಡೆದಿದೆ",
        language="kn",
        ward="Ward 150 - Bellandur",
        area="Bellandur",
        urgency="high",
        status="in_progress",
    )
    c3 = Complaint(
        id="test-loc-3",
        complaint_text="ಬೆಳ್ಳಂದೂರು ರಸ್ತೆ ಕೆಟ್ಟಿದೆ",
        language="kn",
        ward="Ward 150 - Bellandur",
        area="Bellandur",
        urgency="medium",
        status="resolved",
    )
    async_db.add_all([c1, c2, c3])
    await async_db.commit()

    hotspots_resp = await LocationService.get_ward_hotspots(async_db)
    assert hotspots_resp.total_wards_analyzed >= 1

    # Find Bellandur hotspot
    bellandur = next((h for h in hotspots_resp.hotspots if "150" in h.ward), None)
    assert bellandur is not None
    assert bellandur.total_complaints == 3
    assert bellandur.critical_count == 1
    assert bellandur.high_count == 1
    # Severity = (3 * 1.0) + (1 * 3.0) + (1 * 1.5) = 7.5
    assert bellandur.severity_index == 7.5
    assert bellandur.latitude == 12.9257


@pytest.mark.asyncio
async def test_geojson_feature_collection(async_db: AsyncSession):
    """Verifies GeoJSON export format compliance for GIS mapping."""
    geojson = await LocationService.get_geojson(async_db)
    assert geojson.type == "FeatureCollection"
    assert len(geojson.features) > 0

    first_feat = geojson.features[0]
    assert first_feat.type == "Feature"
    assert first_feat.geometry["type"] == "Point"
    assert len(first_feat.geometry["coordinates"]) == 2
    assert "severity_index" in first_feat.properties
    assert "ward" in first_feat.properties


@pytest.mark.asyncio
async def test_api_locations_endpoints():
    """Tests the /api/locations REST endpoints."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Hotspots
        res1 = await client.get("/api/locations/hotspots")
        assert res1.status_code == 200
        data1 = res1.json()
        assert "hotspots" in data1
        assert "chronic_hotspot_count" in data1

        # GeoJSON
        res2 = await client.get("/api/locations/geojson")
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["type"] == "FeatureCollection"

        # Wards Reference
        res3 = await client.get("/api/locations/wards")
        assert res3.status_code == 200
        data3 = res3.json()
        assert data3["total"] >= 10

        # Extract
        res4 = await client.post(
            "/api/locations/extract",
            json={"text": "ವರ್ತೂರು ಕೆರೆ ಬಳಿ ವಿದ್ಯುತ್ ತಂತಿ ತುಂಡಾಗಿದೆ."},
        )
        assert res4.status_code == 200
        data4 = res4.json()
        assert data4["area_en"] == "Varthur"
        assert data4["ward_number"] == "149"


@pytest.mark.asyncio
async def test_complaint_auto_location_extraction_lifecycle(async_db: AsyncSession):
    """Verifies automatic location entity extraction during complaint creation."""
    payload = ComplaintCreate(
        complaint_text="ಮಾರತ್‌ಹಳ್ಳಿಯಲ್ಲಿ ರಸ್ತೆ ಗುಂಡಿ ಬಿದ್ದಿದ್ದು ದಯವಿಟ್ಟು ಡಾಂಬರು ಹಾಕಿ.",
        language="kn",
    )
    created = await ComplaintService.create_complaint(async_db, payload)
    assert created.ward == "Ward 85 - Doddanekkundi"
    assert created.area == "Marathahalli"
    assert created.latitude == 12.9591
    assert created.longitude == 77.6974

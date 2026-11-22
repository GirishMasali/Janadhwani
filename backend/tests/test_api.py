import pytest
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import RequestValidationError

from backend.app.main import app
from backend.app.schemas.complaint import (
    ComplaintCreate,
    ComplaintStatusUpdate,
    ComplaintResponse,
    ComplaintDetailResponse,
    ComplaintAnalysisResponse,
)
from backend.app.schemas.dashboard import (
    DashboardSummaryResponse,
    DepartmentStatsResponse,
    CategoryStatsResponse,
    UrgencyStatsResponse,
    TrendsResponse,
    LocationStatsResponse,
    DuplicateStatsResponse,
)
from backend.app.services.ai_stubs import ai_pipeline
from backend.app.core.logging import StructuredLoggingMiddleware
from backend.app.db.base import Base
from backend.app.db.seed import seed_database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from backend.app.models.complaint import Complaint, ComplaintStatusHistory
from backend.app.models.department import Department, Category


def test_openapi_schema_and_route_registration():
    """Verify that all Phase 3 required endpoints are registered with correct HTTP methods and schemas."""
    openapi = app.openapi()
    paths = openapi["paths"]

    # Core complaint endpoints
    assert "/api/complaints" in paths
    assert "post" in paths["/api/complaints"]
    assert "get" in paths["/api/complaints"]

    assert "/api/complaints/{complaint_id}" in paths
    assert "get" in paths["/api/complaints/{complaint_id}"]

    assert "/api/complaints/{complaint_id}/status" in paths
    assert "patch" in paths["/api/complaints/{complaint_id}/status"]

    assert "/api/complaints/{complaint_id}/analysis" in paths
    assert "get" in paths["/api/complaints/{complaint_id}/analysis"]

    # Dashboard intelligence endpoints
    assert "/api/dashboard/summary" in paths
    assert "get" in paths["/api/dashboard/summary"]

    assert "/api/dashboard/departments" in paths
    assert "get" in paths["/api/dashboard/departments"]

    assert "/api/dashboard/categories" in paths
    assert "get" in paths["/api/dashboard/categories"]

    assert "/api/dashboard/urgency" in paths
    assert "get" in paths["/api/dashboard/urgency"]

    assert "/api/dashboard/trends" in paths
    assert "get" in paths["/api/dashboard/trends"]

    assert "/api/dashboard/locations" in paths
    assert "get" in paths["/api/dashboard/locations"]

    assert "/api/dashboard/duplicates" in paths
    assert "get" in paths["/api/dashboard/duplicates"]

    # Health check
    assert "/api/health" in paths
    assert "get" in paths["/api/health"]

    # Verify OpenAPI info
    assert openapi["info"]["title"] == "JANADHWANI API"
    assert openapi["info"]["version"] == "1.0.0"


def test_complaint_pydantic_validation():
    """Verify robust request validation on Kannada complaint schemas."""
    # Valid complaint in Kannada
    valid_data = {
        "complaint_text": "ನಮ್ಮ ರಸ್ತೆಯಲ್ಲಿ ಕಳೆದ ಒಂದು ವಾರದಿಂದ ಬೀದಿ ದೀಪಗಳು ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ.",
        "language": "kn",
        "area": "Jayanagar",
        "ward": "153",
        "address": "4th Block, 9th Main",
        "latitude": 12.9250,
        "longitude": 77.5938
    }
    complaint = ComplaintCreate(**valid_data)
    assert complaint.complaint_text == valid_data["complaint_text"]
    assert complaint.language == "kn"
    assert complaint.latitude == 12.9250

    # Validation failure: Text too short (< 5 chars)
    with pytest.raises(ValidationError) as exc_info:
        ComplaintCreate(complaint_text="ಏನು")
    assert "complaint_text" in str(exc_info.value)

    # Validation failure: Latitude out of range
    with pytest.raises(ValidationError):
        ComplaintCreate(complaint_text="ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದಿದೆ.", latitude=120.0)

    # Validation on status update: Valid enum
    valid_update = ComplaintStatusUpdate(status="in_progress", comment="Officer dispatched.")
    assert valid_update.status == "in_progress"

    # Validation on status update: Invalid enum
    with pytest.raises(ValidationError):
        ComplaintStatusUpdate(status="invalid_status")


def test_ai_stubs_integrity_and_interface():
    """Verify that Phase 6 baseline ML models predict department, category, and urgency, while duplicates and summary remain stubs."""
    ai_pipeline.load_models()
    assert ai_pipeline.loaded is True

    sample_text = "ನಮ್ಮ ಬಡಾವಣೆಯಲ್ಲಿ ಕುಡಿಯುವ ನೀರು ಬರುತ್ತಿಲ್ಲ."
    analysis = ai_pipeline.analyze_complaint("test-uuid-1", sample_text)

    assert analysis.complaint_id == "test-uuid-1"
    
    # Department: Baseline ML predicted
    assert analysis.department.prediction_type == "department"
    assert analysis.department.predicted_class == "water_supply"
    assert analysis.department.confidence > 0.5
    assert any(term in analysis.department.model_name.lower() for term in ["svm", "linear_svc", "tfidf", "baseline"])

    # Category: Baseline ML predicted
    assert analysis.category.prediction_type == "category"
    assert analysis.category.predicted_class == "no_supply"
    assert analysis.category.confidence > 0.3

    # Urgency: Baseline ML predicted (Medium / High)
    assert analysis.urgency.prediction_type == "urgency"
    assert analysis.urgency.predicted_class in ["low", "medium", "high", "critical"]
    assert analysis.urgency.confidence > 0.0

    # Duplicate detection: Semantic Sentence Transformers active in Phase 8
    assert analysis.duplicate.is_duplicate is False
    assert analysis.duplicate.duplicate_status == "Unique complaint."

    # Summarization: Active in Phase 9
    assert analysis.summary.summary_en is not None
    assert "Water" in analysis.summary.summary_en or "water" in analysis.summary.summary_en.lower()
    # Kannada summary is None for short 1-sentence complaints (< 18 words)
    assert analysis.summary.summary_kn is None
    assert "textrank" in analysis.summary.model_name.lower() or "structured" in analysis.summary.model_name.lower()
    assert "All AI components active" in analysis.note


def test_database_and_complaint_lifecycle():
    """Verify complaint creation, status transition, audit history, and detail responses."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    TestingSession = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)

    with TestingSession() as session:
        seed_database(session)

        water_dept = session.query(Department).filter_by(code="water_supply").first()
        leak_cat = session.query(Category).filter_by(code="pipeline_leakage").first()

        # Create complaint
        c = Complaint(
            id="comp-1234",
            complaint_text="ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ಹರಿಯುತ್ತಿದೆ.",
            language="kn",
            department_id=water_dept.id,
            category_id=leak_cat.id,
            area="Jayanagar",
            ward="153",
            urgency="high",
            status="submitted"
        )
        session.add(c)

        # Initial history
        h1 = ComplaintStatusHistory(
            complaint_id="comp-1234",
            previous_status=None,
            new_status="submitted",
            comment="Complaint submitted by citizen."
        )
        session.add(h1)
        session.commit()

        # Verify query and mapping
        saved = session.query(Complaint).filter_by(id="comp-1234").first()
        assert saved is not None
        assert saved.department.code == "water_supply"
        assert saved.category.code == "pipeline_leakage"
        assert saved.status == "submitted"

        # Update status
        saved.status = "in_progress"
        h2 = ComplaintStatusHistory(
            complaint_id="comp-1234",
            previous_status="submitted",
            new_status="in_progress",
            comment="Junior Engineer assigned to repair leak."
        )
        session.add(h2)
        session.commit()

        # Verify audit history
        history = session.query(ComplaintStatusHistory).filter_by(complaint_id="comp-1234").all()
        assert len(history) == 2
        statuses = [h.new_status for h in history]
        assert "submitted" in statuses
        assert "in_progress" in statuses

    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_dashboard_aggregation_schema_compliance():
    """Verify that dashboard schema responses conform to expected metrics and labels."""
    summary = DashboardSummaryResponse(
        total_complaints=10,
        pending_complaints=4,
        in_progress_complaints=3,
        resolved_complaints=2,
        rejected_complaints=1,
        high_urgency_count=2,
        critical_urgency_count=1,
        data_label="Demo/Sample Data."
    )
    assert summary.total_complaints == 10
    assert summary.data_label == "Demo/Sample Data."

    dept_stats = DepartmentStatsResponse(
        items=[],
        total=0
    )
    assert dept_stats.total == 0

    urgency_stats = UrgencyStatsResponse(
        items=[],
        total=0
    )
    assert urgency_stats.total == 0


def test_error_handlers_hide_stack_traces():
    """Verify that exception handlers conceal raw stack traces and return structured errors."""
    from backend.app.main import http_exception_handler, validation_exception_handler, unhandled_exception_handler
    from starlette.requests import Request

    scope = {
        "type": "http",
        "method": "GET",
        "path": "/api/complaints/missing",
        "headers": [(b"x-request-id", b"test-req-123")]
    }
    request = Request(scope)
    request.state.request_id = "test-req-123"

    # 404 HTTP Exception
    http_exc = StarletteHTTPException(status_code=404, detail="Complaint not found")
    res_404 = http_exception_handler(request, http_exc)
    assert res_404.status_code == 404
    body_404 = res_404.body.decode()
    assert "HTTP_ERROR" in body_404
    assert "Traceback" not in body_404
    assert "test-req-123" in body_404

    # 500 Unhandled Exception
    res_500 = unhandled_exception_handler(request, RuntimeError("Sensitive database secret failure!"))
    assert res_500.status_code == 500
    body_500 = res_500.body.decode()
    assert "INTERNAL_SERVER_ERROR" in body_500
    assert "Sensitive database secret failure!" not in body_500  # Stack trace & secret hidden!
    assert "Traceback" not in body_500

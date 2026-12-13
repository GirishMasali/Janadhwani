from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_db_session
from backend.app.core.auth import get_current_officer, get_current_user, get_current_user_optional
from backend.app.models.user import User
from backend.app.schemas.common import PaginatedResponse
from backend.app.schemas.complaint import (
    CitizenDashboardSummaryResponse,
    ComplaintAnalysisResponse,
    ComplaintCreate,
    ComplaintDetailResponse,
    ComplaintFeedbackCreate,
    ComplaintFeedbackResponse,
    ComplaintPreviewRequest,
    ComplaintPreviewResponse,
    ComplaintResponse,
    ComplaintStatusUpdate,
)
from backend.app.services.complaint_service import ComplaintService

router = APIRouter()


@router.post(
    "/preview",
    response_model=ComplaintPreviewResponse,
    status_code=status.HTTP_200_OK,
    summary="Run live AI/NLP preview without persisting complaint",
)
async def preview_complaint(
    preview_in: ComplaintPreviewRequest,
    db: AsyncSession = Depends(get_db_session),
):
    """Executes the backend Kannada NLP/AI triage pipeline for live citizen review."""
    return await ComplaintService.preview_complaint(db, preview_in)


@router.post(
    "",
    response_model=ComplaintDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a new citizen grievance in Kannada"
)
async def submit_complaint(
    complaint_in: ComplaintCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    """Submits a new citizen grievance in Kannada and initiates AI classification and triage."""
    citizen_user_id = current_user.id if current_user else None
    return await ComplaintService.create_complaint(db, complaint_in, citizen_user_id=citizen_user_id)


@router.get(
    "/my/summary",
    response_model=CitizenDashboardSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Get authenticated citizen grievance summary counts",
)
async def get_my_summary(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    return await ComplaintService.get_citizen_summary(db, current_user.id)


@router.get(
    "/my",
    response_model=PaginatedResponse[ComplaintResponse],
    status_code=status.HTTP_200_OK,
    summary="List grievances submitted by the authenticated citizen",
)
async def list_my_complaints(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    return await ComplaintService.get_complaints(
        db=db,
        page=page,
        page_size=page_size,
        status=status_filter,
        search=search,
        citizen_user_id=current_user.id,
    )


@router.get(
    "",
    response_model=PaginatedResponse[ComplaintResponse],
    status_code=status.HTTP_200_OK,
    summary="List complaints with search and multi-criteria filtering"
)
async def list_complaints(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    department_id: Optional[str] = Query(None, description="Filter by department ID or code"),
    category_id: Optional[str] = Query(None, description="Filter by category ID or code"),
    urgency: Optional[str] = Query(None, pattern="^(low|medium|high|critical)$", description="Filter by urgency"),
    status: Optional[str] = Query(None, pattern="^(submitted|registered|acknowledged|in_progress|escalated|resolved|closed|rejected)$", description="Filter by status"),
    ward: Optional[str] = Query(None, description="Filter by ward name or number"),
    area: Optional[str] = Query(None, description="Filter by area name"),
    search: Optional[str] = Query(None, description="Text search in complaint or address"),
    date: Optional[str] = Query(None, description="Filter by registration date (YYYY-MM-DD)"),
    sort_by: str = Query("created_at", pattern="^(created_at|urgency|status|ward)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    db: AsyncSession = Depends(get_db_session)
):
    """Returns a paginated list of complaints matching filter criteria."""
    return await ComplaintService.get_complaints(
        db=db,
        page=page,
        page_size=page_size,
        department_id=department_id,
        category_id=category_id,
        urgency=urgency,
        status=status,
        ward=ward,
        area=area,
        search=search,
        date=date,
        sort_by=sort_by,
        sort_order=sort_order,
    )


@router.get(
    "/{complaint_id}",
    response_model=ComplaintDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Get detailed complaint information by ID"
)
async def get_complaint(
    complaint_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """Fetches complete complaint details including status audit history and AI analysis."""
    complaint = await ComplaintService.get_complaint_by_id(db, complaint_id)
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with ID '{complaint_id}' not found."
        )
    return complaint


@router.patch(
    "/{complaint_id}/status",
    response_model=ComplaintDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Update complaint resolution status"
)
async def update_status(
    complaint_id: str,
    status_in: ComplaintStatusUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    """Updates complaint resolution status and writes an audit record."""
    if current_user and current_user.role not in ("admin", "officer", "staff"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only authorized Ward Nodal Officers or Administrators can update complaint status.",
        )
    user_id = current_user.id if current_user else None
    updated = await ComplaintService.update_complaint_status(db, complaint_id, status_in, user_id=user_id)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with ID '{complaint_id}' not found."
        )
    return updated


@router.post(
    "/{complaint_id}/escalate",
    response_model=ComplaintDetailResponse,
    status_code=status.HTTP_200_OK,
    summary="Escalate a grievance with an official escalation reason",
)
async def escalate_complaint(
    complaint_id: str,
    status_in: ComplaintStatusUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_officer: User = Depends(get_current_officer),
):
    escalate_payload = ComplaintStatusUpdate(
        status="escalated",
        comment=status_in.comment or "Escalated by Ward Nodal Officer for priority intervention.",
    )
    updated = await ComplaintService.update_complaint_status(
        db, complaint_id, escalate_payload, user_id=current_officer.id
    )
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with ID '{complaint_id}' not found.",
        )
    return updated


@router.get(
    "/{complaint_id}/analysis",
    response_model=ComplaintAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Get AI analysis details for a complaint"
)
async def get_analysis(
    complaint_id: str,
    db: AsyncSession = Depends(get_db_session)
):
    """Retrieves AI pipeline classification, urgency, duplicate detection, and summary metadata."""
    analysis = await ComplaintService.get_complaint_analysis(db, complaint_id)
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis for complaint '{complaint_id}' not found."
        )
    return analysis


@router.post(
    "/{complaint_id}/feedback",
    response_model=ComplaintFeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit citizen satisfaction rating and feedback for a resolved grievance",
)
async def submit_feedback(
    complaint_id: str,
    feedback_in: ComplaintFeedbackCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: Optional[User] = Depends(get_current_user_optional),
):
    user_id = current_user.id if current_user else None
    result, err = await ComplaintService.submit_feedback(db, complaint_id, feedback_in, user_id=user_id)
    if err == "NOT_FOUND":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found.")
    if err == "NOT_RESOLVED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Feedback can only be submitted after the grievance is resolved.",
        )
    if err == "ALREADY_SUBMITTED":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Feedback has already been recorded for this grievance.",
        )
    return result

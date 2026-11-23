from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_db_session
from backend.app.schemas.common import PaginatedResponse
from backend.app.schemas.complaint import (
    ComplaintAnalysisResponse,
    ComplaintCreate,
    ComplaintDetailResponse,
    ComplaintResponse,
    ComplaintStatusUpdate,
)
from backend.app.services.complaint_service import ComplaintService

router = APIRouter()


@router.post(
    "",
    response_model=ComplaintDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a new citizen grievance in Kannada"
)
async def submit_complaint(
    complaint_in: ComplaintCreate,
    db: AsyncSession = Depends(get_db_session)
):
    """Submits a new citizen grievance in Kannada and initiates AI classification and triage."""
    return await ComplaintService.create_complaint(db, complaint_in)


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
    status: Optional[str] = Query(None, pattern="^(submitted|registered|in_progress|resolved|rejected)$", description="Filter by status"),
    area: Optional[str] = Query(None, description="Filter by area name"),
    search: Optional[str] = Query(None, description="Text search in complaint or address"),
    date: Optional[str] = Query(None, description="Filter by registration date (YYYY-MM-DD)"),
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
        area=area,
        search=search,
        date=date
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
    db: AsyncSession = Depends(get_db_session)
):
    """Updates complaint resolution status and writes an audit record."""
    updated = await ComplaintService.update_complaint_status(db, complaint_id, status_in)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint with ID '{complaint_id}' not found."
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
            detail=f"Complaint with ID '{complaint_id}' not found."
        )
    return analysis

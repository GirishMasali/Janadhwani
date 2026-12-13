import csv
import io
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_db_session
from backend.app.core.auth import get_current_officer
from backend.app.models.complaint import Complaint
from backend.app.models.duplicate import ComplaintCluster
from backend.app.models.user import User
from backend.app.services.complaint_service import ComplaintService
from backend.app.schemas.dashboard import (
    CategoryStatsResponse,
    DashboardSummaryResponse,
    DepartmentStatsResponse,
    DuplicateStatsResponse,
    LocationStatsResponse,
    TrendsResponse,
    UrgencyStatsResponse,
)
from backend.app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get(
    "/summary",
    response_model=DashboardSummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Get overall grievance triage summary"
)
async def get_summary(db: AsyncSession = Depends(get_db_session)):
    """Provides key municipal performance indicators: total, pending, resolved, and critical counts."""
    return await DashboardService.get_summary(db)


@router.get(
    "/departments",
    response_model=DepartmentStatsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get grievance distribution by civic department"
)
async def get_departments_stats(db: AsyncSession = Depends(get_db_session)):
    """Returns complaint volume and percentage breakdown across departments."""
    return await DashboardService.get_departments_stats(db)


@router.get(
    "/categories",
    response_model=CategoryStatsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get grievance distribution by issue category"
)
async def get_categories_stats(db: AsyncSession = Depends(get_db_session)):
    """Returns granular category-level grievance metrics."""
    return await DashboardService.get_categories_stats(db)


@router.get(
    "/urgency",
    response_model=UrgencyStatsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get urgency level distribution"
)
async def get_urgency_stats(db: AsyncSession = Depends(get_db_session)):
    """Returns breakdown of grievances by urgency: low, medium, high, and critical."""
    return await DashboardService.get_urgency_stats(db)


@router.get(
    "/trends",
    response_model=TrendsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get chronological submission and resolution trends"
)
async def get_trends(db: AsyncSession = Depends(get_db_session)):
    """Returns time-series submission and resolution counts over the last 30 days."""
    return await DashboardService.get_trends(db)


@router.get(
    "/locations",
    response_model=LocationStatsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get geographic and ward-wise grievance concentrations"
)
async def get_locations_stats(db: AsyncSession = Depends(get_db_session)):
    """Returns location-ranked complaints density and critical issue counts."""
    return await DashboardService.get_locations_stats(db)


@router.get(
    "/duplicates",
    response_model=DuplicateStatsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get semantic duplicate detection and clustering statistics"
)
async def get_duplicates_stats(db: AsyncSession = Depends(get_db_session)):
    """Returns duplicate rates and active recurring problem clusters."""
    return await DashboardService.get_duplicates_stats(db)


@router.get(
    "/clusters/{cluster_id}",
    status_code=status.HTTP_200_OK,
    summary="Inspect individual complaints belonging to a semantic cluster",
)
async def get_cluster_complaints(
    cluster_id: str,
    db: AsyncSession = Depends(get_db_session),
):
    clust_res = await db.execute(select(ComplaintCluster).filter(ComplaintCluster.id == cluster_id))
    cluster = clust_res.scalar_one_or_none()
    if not cluster:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cluster not found.")

    comp_res = await db.execute(
        select(Complaint)
        .options(selectinload(Complaint.department), selectinload(Complaint.category))
        .filter(Complaint.cluster_id == cluster_id)
        .order_by(Complaint.created_at.desc())
    )
    items = [ComplaintService._map_to_response(c) for c in comp_res.scalars().all()]
    return {
        "cluster_id": cluster.id,
        "cluster_name": cluster.cluster_name,
        "area": cluster.area,
        "complaint_count": cluster.complaint_count,
        "complaints": items,
    }


@router.get(
    "/export",
    status_code=status.HTTP_200_OK,
    summary="Export genuine database grievances as CSV for official reporting",
)
async def export_grievances_csv(
    db: AsyncSession = Depends(get_db_session),
    current_officer: User = Depends(get_current_officer),
):
    res = await db.execute(
        select(Complaint)
        .options(selectinload(Complaint.department), selectinload(Complaint.category))
        .order_by(Complaint.created_at.desc())
    )
    rows = res.scalars().all()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "Tracking ID",
        "Created At (UTC)",
        "Department",
        "Category",
        "Urgency",
        "Status",
        "Ward",
        "Area",
        "Complaint Text",
    ])
    for c in rows:
        tracking = f"JD-2026-{c.id[:8].upper()}"
        writer.writerow([
            tracking,
            c.created_at.isoformat() if c.created_at else "",
            c.department.name_en if c.department else "",
            c.category.name_en if c.category else "",
            c.urgency,
            c.status,
            c.ward or "",
            c.area or "",
            c.complaint_text,
        ])

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="janadhwani_grievances_report.csv"'},
    )

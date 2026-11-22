from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import get_db_session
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

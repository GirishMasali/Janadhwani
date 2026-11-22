from typing import List, Optional
from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    total_complaints: int
    pending_complaints: int
    in_progress_complaints: int
    resolved_complaints: int
    rejected_complaints: int
    high_urgency_count: int
    critical_urgency_count: int
    data_label: str = "Demo/Sample Data."


class DepartmentStatItem(BaseModel):
    department_id: Optional[int]
    code: str
    name_en: str
    name_kn: str
    count: int
    percentage: float


class DepartmentStatsResponse(BaseModel):
    items: List[DepartmentStatItem]
    total: int


class CategoryStatItem(BaseModel):
    category_id: Optional[int]
    code: str
    name_en: str
    name_kn: str
    department_code: Optional[str]
    count: int


class CategoryStatsResponse(BaseModel):
    items: List[CategoryStatItem]
    total: int


class UrgencyStatItem(BaseModel):
    urgency: str
    count: int
    percentage: float


class UrgencyStatsResponse(BaseModel):
    items: List[UrgencyStatItem]
    total: int


class TrendPoint(BaseModel):
    date: str
    submitted_count: int
    resolved_count: int


class TrendsResponse(BaseModel):
    points: List[TrendPoint]
    period: str = "last_30_days"


class LocationStatItem(BaseModel):
    area: str
    ward: Optional[str] = None
    count: int
    critical_count: int
    top_department: Optional[str] = None


class LocationStatsResponse(BaseModel):
    items: List[LocationStatItem]
    total_areas: int


class DuplicateClusterSummary(BaseModel):
    cluster_id: str
    cluster_name: str
    area: Optional[str]
    complaint_count: int


class DuplicateStatsResponse(BaseModel):
    total_duplicates_detected: int
    total_clusters: int
    duplicate_rate_percentage: float
    clusters: List[DuplicateClusterSummary] = []

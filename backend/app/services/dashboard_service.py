from typing import List
from sqlalchemy import func, select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.complaint import Complaint
from backend.app.models.department import Department, Category
from backend.app.models.duplicate import DuplicateRelation, ComplaintCluster
from backend.app.schemas.dashboard import (
    CategoryStatItem,
    CategoryStatsResponse,
    DashboardSummaryResponse,
    DepartmentStatItem,
    DepartmentStatsResponse,
    DuplicateClusterSummary,
    DuplicateStatsResponse,
    LocationStatItem,
    LocationStatsResponse,
    TrendPoint,
    TrendsResponse,
    UrgencyStatItem,
    UrgencyStatsResponse,
)


class DashboardService:
    @classmethod
    async def get_summary(cls, db: AsyncSession) -> DashboardSummaryResponse:
        total = await db.scalar(select(func.count(Complaint.id))) or 0
        pending = await db.scalar(select(func.count(Complaint.id)).filter(Complaint.status == "submitted")) or 0
        in_progress = await db.scalar(select(func.count(Complaint.id)).filter(Complaint.status == "in_progress")) or 0
        resolved = await db.scalar(select(func.count(Complaint.id)).filter(Complaint.status == "resolved")) or 0
        rejected = await db.scalar(select(func.count(Complaint.id)).filter(Complaint.status == "rejected")) or 0
        high = await db.scalar(select(func.count(Complaint.id)).filter(Complaint.urgency == "high")) or 0
        critical = await db.scalar(select(func.count(Complaint.id)).filter(Complaint.urgency == "critical")) or 0

        return DashboardSummaryResponse(
            total_complaints=total,
            pending_complaints=pending,
            in_progress_complaints=in_progress,
            resolved_complaints=resolved,
            rejected_complaints=rejected,
            high_urgency_count=high,
            critical_urgency_count=critical,
            data_label="Demo/Sample Data."
        )

    @classmethod
    async def get_departments_stats(cls, db: AsyncSession) -> DepartmentStatsResponse:
        total = await db.scalar(select(func.count(Complaint.id))) or 0
        query = (
            select(
                Department.id,
                Department.code,
                Department.name_en,
                Department.name_kn,
                func.count(Complaint.id).label("count")
            )
            .outerjoin(Complaint, Complaint.department_id == Department.id)
            .group_by(Department.id, Department.code, Department.name_en, Department.name_kn)
            .order_by(desc("count"))
        )
        res = await db.execute(query)
        rows = res.all()

        items = [
            DepartmentStatItem(
                department_id=r[0],
                code=r[1],
                name_en=r[2],
                name_kn=r[3],
                count=r[4],
                percentage=round((r[4] / total * 100), 2) if total > 0 else 0.0
            )
            for r in rows
        ]
        return DepartmentStatsResponse(items=items, total=total)

    @classmethod
    async def get_categories_stats(cls, db: AsyncSession) -> CategoryStatsResponse:
        total = await db.scalar(select(func.count(Complaint.id))) or 0
        query = (
            select(
                Category.id,
                Category.code,
                Category.name_en,
                Category.name_kn,
                Department.code.label("department_code"),
                func.count(Complaint.id).label("count")
            )
            .join(Department, Category.department_id == Department.id)
            .outerjoin(Complaint, Complaint.category_id == Category.id)
            .group_by(Category.id, Category.code, Category.name_en, Category.name_kn, Department.code)
            .order_by(desc("count"))
        )
        res = await db.execute(query)
        rows = res.all()

        items = [
            CategoryStatItem(
                category_id=r[0],
                code=r[1],
                name_en=r[2],
                name_kn=r[3],
                department_code=r[4],
                count=r[5]
            )
            for r in rows
        ]
        return CategoryStatsResponse(items=items, total=total)

    @classmethod
    async def get_urgency_stats(cls, db: AsyncSession) -> UrgencyStatsResponse:
        total = await db.scalar(select(func.count(Complaint.id))) or 0
        query = (
            select(Complaint.urgency, func.count(Complaint.id).label("count"))
            .group_by(Complaint.urgency)
        )
        res = await db.execute(query)
        counts_dict = {r[0]: r[1] for r in res.all()}

        urgencies = ["low", "medium", "high", "critical"]
        items = [
            UrgencyStatItem(
                urgency=u,
                count=counts_dict.get(u, 0),
                percentage=round((counts_dict.get(u, 0) / total * 100), 2) if total > 0 else 0.0
            )
            for u in urgencies
        ]
        return UrgencyStatsResponse(items=items, total=total)

    @classmethod
    async def get_trends(cls, db: AsyncSession) -> TrendsResponse:
        # Group by date of creation
        query = (
            select(
                func.date(Complaint.created_at).label("day"),
                func.count(Complaint.id).label("submitted_count"),
                func.count(func.nullif(Complaint.status != "resolved", True)).label("resolved_count")
            )
            .group_by(func.date(Complaint.created_at))
            .order_by(func.date(Complaint.created_at).desc())
            .limit(30)
        )
        res = await db.execute(query)
        rows = res.all()

        points = [
            TrendPoint(
                date=str(r[0]) if r[0] else "unknown",
                submitted_count=r[1] or 0,
                resolved_count=r[2] or 0
            )
            for r in rows
        ]
        return TrendsResponse(points=points, period="last_30_days")

    @classmethod
    async def get_locations_stats(cls, db: AsyncSession) -> LocationStatsResponse:
        query = (
            select(
                Complaint.area,
                Complaint.ward,
                func.count(Complaint.id).label("count"),
                func.sum(
                    func.case((Complaint.urgency == "critical", 1), else_=0)
                ).label("critical_count")
            )
            .filter(Complaint.area.isnot(None))
            .group_by(Complaint.area, Complaint.ward)
            .order_by(desc("count"))
        )
        res = await db.execute(query)
        rows = res.all()

        items = [
            LocationStatItem(
                area=r[0] or "Unknown",
                ward=r[1],
                count=r[2] or 0,
                critical_count=r[3] or 0
            )
            for r in rows
        ]
        return LocationStatsResponse(items=items, total_areas=len(items))

    @classmethod
    async def get_duplicates_stats(cls, db: AsyncSession) -> DuplicateStatsResponse:
        total_complaints = await db.scalar(select(func.count(Complaint.id))) or 0
        total_dups = await db.scalar(
            select(func.count(DuplicateRelation.id)).filter(DuplicateRelation.duplicate_status == "duplicate")
        ) or 0
        total_clusters = await db.scalar(select(func.count(ComplaintCluster.id))) or 0

        clusters_query = select(ComplaintCluster).order_by(ComplaintCluster.complaint_count.desc()).limit(10)
        clusters_res = await db.execute(clusters_query)
        clusters = clusters_res.scalars().all()

        cluster_items = [
            DuplicateClusterSummary(
                cluster_id=c.id,
                cluster_name=c.cluster_name,
                area=c.area,
                complaint_count=c.complaint_count
            )
            for c in clusters
        ]

        rate = round((total_dups / total_complaints * 100), 2) if total_complaints > 0 else 0.0

        return DuplicateStatsResponse(
            total_duplicates_detected=total_dups,
            total_clusters=total_clusters,
            duplicate_rate_percentage=rate,
            clusters=cluster_items
        )

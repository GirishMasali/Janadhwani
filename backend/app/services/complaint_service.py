import uuid
from typing import Optional, Tuple, List
from sqlalchemy import func, select, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.complaint import Complaint, ComplaintStatusHistory
from backend.app.models.department import Department, Category
from backend.app.schemas.complaint import (
    ComplaintCreate,
    ComplaintResponse,
    ComplaintDetailResponse,
    ComplaintStatusUpdate,
    ComplaintAnalysisResponse,
    StatusHistoryItem,
)
from backend.app.schemas.common import PaginatedResponse
from backend.app.services.ai_stubs import ai_pipeline
from backend.app.nlp.preprocessing import kannada_pipeline


class ComplaintService:
    @staticmethod
    def _map_to_response(c: Complaint) -> ComplaintResponse:
        return ComplaintResponse(
            id=c.id,
            complaint_text=c.complaint_text,
            language=c.language,
            department_id=c.department_id,
            department_code=c.department.code if c.department else None,
            department_name_en=c.department.name_en if c.department else None,
            department_name_kn=c.department.name_kn if c.department else None,
            category_id=c.category_id,
            category_code=c.category.code if c.category else None,
            category_name_en=c.category.name_en if c.category else None,
            category_name_kn=c.category.name_kn if c.category else None,
            urgency=c.urgency,
            status=c.status,
            summary_en=c.summary_en,
            summary_kn=c.summary_kn,
            area=c.area,
            ward=c.ward,
            address=c.address,
            latitude=c.latitude,
            longitude=c.longitude,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )

    @classmethod
    async def create_complaint(
        cls, db: AsyncSession, complaint_in: ComplaintCreate
    ) -> ComplaintResponse:
        complaint_id = str(uuid.uuid4())
        cleaned_text = kannada_pipeline.storage_clean(complaint_in.complaint_text)

        # 1. Resolve location from inputs or extract from Kannada text
        ward_val = complaint_in.ward.strip() if complaint_in.ward else None
        area_val = complaint_in.area.strip() if complaint_in.area else None
        lat_val = complaint_in.latitude
        lon_val = complaint_in.longitude

        from backend.app.nlp.preprocessing.location_extractor import kannada_location_extractor
        extracted = kannada_location_extractor.extract_from_text(cleaned_text)
        if extracted:
            # If text explicitly mentions a specific locality (like Jayanagar, Rajajinagar),
            # prioritize the extracted locality over the form's default ward
            if not area_val or (ward_val and "150" in ward_val and extracted.ward_number != "150"):
                ward_val = extracted.ward_name_en
                area_val = extracted.area_en
                lat_val = extracted.latitude
                lon_val = extracted.longitude
            elif not ward_val:
                ward_val = extracted.ward_name_en
                area_val = extracted.area_en
                lat_val = extracted.latitude
                lon_val = extracted.longitude
        elif not ward_val:
            ward_val = "Ward 150 - Bellandur"

        # 2. Execute Multi-Task AI Intelligence Pipeline
        ai_analysis = ai_pipeline.analyze_complaint(
            complaint_id=complaint_id,
            text=cleaned_text,
            status="submitted",
            ward=ward_val,
            area=area_val
        )
        dept_code = ai_analysis.department.predicted_class
        cat_code = ai_analysis.category.predicted_class
        urgency_val = ai_analysis.urgency.predicted_class
        summary_en_val = ai_analysis.summary.summary_en
        summary_kn_val = ai_analysis.summary.summary_kn
        cluster_id_val = ai_analysis.duplicate.cluster_id if ai_analysis.duplicate.is_duplicate else None

        # 3. Resolve Database Foreign Keys for Department and Category
        dept_id: Optional[int] = None
        cat_id: Optional[int] = None

        if dept_code:
            dept_res = await db.execute(select(Department).filter(Department.code == dept_code))
            dept_row = dept_res.scalar_one_or_none()
            if dept_row:
                dept_id = dept_row.id
                if cat_code:
                    cat_res = await db.execute(
                        select(Category).filter(
                            Category.code == cat_code,
                            Category.department_id == dept_row.id
                        )
                    )
                    cat_row = cat_res.scalar_one_or_none()
                    if not cat_row:
                        cat_res = await db.execute(select(Category).filter(Category.code == cat_code))
                        cat_row = cat_res.scalar_one_or_none()
                    if cat_row:
                        cat_id = cat_row.id

        # 4. Construct Complaint record with classified intelligence
        complaint = Complaint(
            id=complaint_id,
            complaint_text=cleaned_text,
            language=complaint_in.language,
            department_id=dept_id,
            category_id=cat_id,
            urgency=urgency_val,
            summary_en=summary_en_val,
            summary_kn=summary_kn_val,
            cluster_id=cluster_id_val,
            area=area_val,
            ward=ward_val,
            address=complaint_in.address.strip() if complaint_in.address else None,
            latitude=lat_val,
            longitude=lon_val,
            citizen_name=complaint_in.citizen_name.strip() if complaint_in.citizen_name else None,
            citizen_contact=complaint_in.citizen_contact.strip() if complaint_in.citizen_contact else None,
            status="submitted",
        )
        db.add(complaint)

        # 5. Audit status history record
        audit_comment = (
            f"Grievance registered and triaged via Janadhwani AI: "
            f"Department={dept_code}, Category={cat_code}, Urgency={urgency_val}."
        )
        status_history = ComplaintStatusHistory(
            complaint_id=complaint_id,
            previous_status=None,
            new_status="submitted",
            comment=audit_comment
        )
        db.add(status_history)

        # 6. If duplicate detected, record duplicate relation
        if ai_analysis.duplicate.is_duplicate and ai_analysis.duplicate.similar_complaint_ids:
            from backend.app.models.duplicate import DuplicateRelation
            for sim_id in ai_analysis.duplicate.similar_complaint_ids:
                dup_rel = DuplicateRelation(
                    source_complaint_id=complaint_id,
                    target_complaint_id=sim_id,
                    similarity_score=ai_analysis.duplicate.confidence_score,
                    duplicate_status="duplicate"
                )
                db.add(dup_rel)

        await db.commit()

        # Re-fetch with relationships loaded
        return await cls.get_complaint_by_id(db, complaint_id)

    @classmethod
    async def get_complaints(
        cls,
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20,
        department_id: Optional[int] = None,
        category_id: Optional[int] = None,
        urgency: Optional[str] = None,
        status: Optional[str] = None,
        area: Optional[str] = None,
        search: Optional[str] = None,
    ) -> PaginatedResponse[ComplaintResponse]:
        query = select(Complaint).options(
            selectinload(Complaint.department),
            selectinload(Complaint.category)
        )

        if department_id:
            query = query.filter(Complaint.department_id == department_id)
        if category_id:
            query = query.filter(Complaint.category_id == category_id)
        if urgency:
            query = query.filter(Complaint.urgency == urgency)
        if status:
            query = query.filter(Complaint.status == status)
        if area:
            query = query.filter(Complaint.area.ilike(f"%{area}%"))
        if search:
            query = query.filter(
                or_(
                    Complaint.complaint_text.ilike(f"%{search}%"),
                    Complaint.address.ilike(f"%{search}%"),
                    Complaint.area.ilike(f"%{search}%")
                )
            )

        # Count total matches
        count_query = select(func.count()).select_from(query.subquery())
        total_res = await db.execute(count_query)
        total = total_res.scalar() or 0

        # Paging
        offset = (page - 1) * page_size
        query = query.order_by(Complaint.created_at.desc()).offset(offset).limit(page_size)

        result = await db.execute(query)
        complaints = result.scalars().all()

        items = [cls._map_to_response(c) for c in complaints]
        total_pages = (total + page_size - 1) // page_size if total > 0 else 1

        return PaginatedResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )

    @classmethod
    async def get_complaint_by_id(
        cls, db: AsyncSession, complaint_id: str
    ) -> Optional[ComplaintDetailResponse]:
        query = (
            select(Complaint)
            .options(
                selectinload(Complaint.department),
                selectinload(Complaint.category),
                selectinload(Complaint.status_history)
            )
            .filter(Complaint.id == complaint_id)
        )
        result = await db.execute(query)
        c = result.scalar_one_or_none()
        if not c:
            return None

        base_resp = cls._map_to_response(c)
        history_items = [
            StatusHistoryItem(
                id=h.id,
                previous_status=h.previous_status,
                new_status=h.new_status,
                comment=h.comment,
                created_at=h.created_at
            )
            for h in sorted(c.status_history, key=lambda x: x.created_at, reverse=True)
        ]

        analysis = ai_pipeline.analyze_complaint(c.id, c.complaint_text, c.status)

        return ComplaintDetailResponse(
            **base_resp.model_dump(),
            citizen_name=c.citizen_name,
            citizen_contact=c.citizen_contact,
            cluster_id=c.cluster_id,
            status_history=history_items,
            analysis=analysis
        )

    @classmethod
    async def update_complaint_status(
        cls,
        db: AsyncSession,
        complaint_id: str,
        status_in: ComplaintStatusUpdate,
        user_id: Optional[int] = None
    ) -> Optional[ComplaintDetailResponse]:
        query = select(Complaint).filter(Complaint.id == complaint_id)
        result = await db.execute(query)
        complaint = result.scalar_one_or_none()
        if not complaint:
            return None

        previous_status = complaint.status
        complaint.status = status_in.status

        history = ComplaintStatusHistory(
            complaint_id=complaint_id,
            previous_status=previous_status,
            new_status=status_in.status,
            changed_by_user_id=user_id,
            comment=status_in.comment
        )
        db.add(history)
        await db.commit()

        return await cls.get_complaint_by_id(db, complaint_id)

    @classmethod
    async def get_complaint_analysis(
        cls, db: AsyncSession, complaint_id: str
    ) -> Optional[ComplaintAnalysisResponse]:
        query = select(Complaint).filter(Complaint.id == complaint_id)
        result = await db.execute(query)
        complaint = result.scalar_one_or_none()
        if not complaint:
            return None

        return ai_pipeline.analyze_complaint(
            complaint.id,
            complaint.complaint_text,
            complaint.status
        )

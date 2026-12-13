import uuid
from typing import Optional, Tuple, List
from sqlalchemy import func, select, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.complaint import Complaint, ComplaintFeedback, ComplaintStatusHistory
from backend.app.models.department import Department, Category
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
    StatusHistoryItem,
)
from backend.app.schemas.common import PaginatedResponse
from backend.app.services.ai_stubs import ai_pipeline
from backend.app.nlp.preprocessing import kannada_pipeline


class ComplaintService:
    @staticmethod
    def _map_to_response(c: Complaint) -> ComplaintResponse:
        from datetime import timezone
        tracking_code = f"JD-2026-{c.id[:8].upper()}" if c.id else "JD-2026-REGISTERED"
        created_val = c.created_at
        if created_val and created_val.tzinfo is None:
            created_val = created_val.replace(tzinfo=timezone.utc)
        updated_val = c.updated_at
        if updated_val and updated_val.tzinfo is None:
            updated_val = updated_val.replace(tzinfo=timezone.utc)

        return ComplaintResponse(
            id=c.id,
            tracking_id=tracking_code,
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
            duration=c.duration,
            created_at=created_val,
            updated_at=updated_val,
        )

    @classmethod
    async def create_complaint(
        cls,
        db: AsyncSession,
        complaint_in: ComplaintCreate,
        citizen_user_id: Optional[int] = None,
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
            citizen_user_id=citizen_user_id,
            duration=complaint_in.duration.strip() if complaint_in.duration else None,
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
        department_id: Optional[object] = None,
        category_id: Optional[object] = None,
        urgency: Optional[str] = None,
        status: Optional[str] = None,
        area: Optional[str] = None,
        ward: Optional[str] = None,
        search: Optional[str] = None,
        date: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        citizen_user_id: Optional[int] = None,
    ) -> PaginatedResponse[ComplaintResponse]:
        query = select(Complaint).options(
            selectinload(Complaint.department),
            selectinload(Complaint.category)
        )

        if citizen_user_id is not None:
            query = query.filter(Complaint.citizen_user_id == citizen_user_id)

        if department_id is not None and str(department_id).strip():
            dept_str = str(department_id).strip()
            if dept_str.isdigit():
                query = query.filter(Complaint.department_id == int(dept_str))
            else:
                dept_res = await db.execute(select(Department.id).filter(Department.code == dept_str))
                matched_dept_id = dept_res.scalar_one_or_none()
                if matched_dept_id:
                    query = query.filter(Complaint.department_id == matched_dept_id)
                else:
                    query = query.filter(Complaint.department.has(Department.code == dept_str))

        if category_id is not None and str(category_id).strip():
            cat_str = str(category_id).strip()
            if cat_str.isdigit():
                query = query.filter(Complaint.category_id == int(cat_str))
            else:
                cat_res = await db.execute(select(Category.id).filter(Category.code == cat_str))
                matched_cat_id = cat_res.scalar_one_or_none()
                if matched_cat_id:
                    query = query.filter(Complaint.category_id == matched_cat_id)
                else:
                    query = query.filter(Complaint.category.has(Category.code == cat_str))

        if urgency:
            query = query.filter(Complaint.urgency == urgency)
        if status:
            if status in ("submitted", "registered"):
                query = query.filter(or_(Complaint.status == "submitted", Complaint.status == "registered"))
            else:
                query = query.filter(Complaint.status == status)
        if ward:
            query = query.filter(Complaint.ward.ilike(f"%{ward}%"))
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
        if date and str(date).strip():
            date_clean = str(date).strip()[:10]
            query = query.filter(
                or_(
                    func.date(Complaint.created_at) == date_clean,
                    func.date(Complaint.created_at, "+05:30") == date_clean
                )
            )

        # Count total matches
        count_query = select(func.count()).select_from(query.subquery())
        total_res = await db.execute(count_query)
        total = total_res.scalar() or 0

        # Sorting & Paging
        sort_col = Complaint.created_at
        if sort_by == "urgency":
            sort_col = Complaint.urgency
        elif sort_by == "status":
            sort_col = Complaint.status
        elif sort_by == "ward":
            sort_col = Complaint.ward

        order_expr = sort_col.asc() if (sort_order or "").lower() == "asc" else sort_col.desc()
        offset = (page - 1) * page_size
        query = query.order_by(order_expr).offset(offset).limit(page_size)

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
        clean_id = complaint_id.strip()
        if clean_id.upper().startswith("JD-2026-"):
            clean_id = clean_id[8:]

        query = (
            select(Complaint)
            .options(
                selectinload(Complaint.department),
                selectinload(Complaint.category),
                selectinload(Complaint.status_history),
                selectinload(Complaint.feedback),
            )
            .filter(or_(Complaint.id == clean_id, Complaint.id.ilike(f"{clean_id}%")))
        )
        result = await db.execute(query)
        c = result.scalar_one_or_none()
        if not c:
            return None

        from datetime import timezone
        base_resp = cls._map_to_response(c)
        history_items = []
        for h in sorted(c.status_history, key=lambda x: x.created_at, reverse=True):
            ts = h.created_at
            if ts and ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
            history_items.append(
                StatusHistoryItem(
                    id=h.id,
                    previous_status=h.previous_status,
                    new_status=h.new_status,
                    comment=h.comment,
                    created_at=ts
                )
            )

        feedback_resp = None
        if c.feedback:
            fb_ts = c.feedback.created_at
            if fb_ts and fb_ts.tzinfo is None:
                fb_ts = fb_ts.replace(tzinfo=timezone.utc)
            feedback_resp = ComplaintFeedbackResponse(
                id=c.feedback.id,
                complaint_id=c.feedback.complaint_id,
                rating=c.feedback.rating,
                comment=c.feedback.comment,
                created_at=fb_ts,
            )

        analysis = ai_pipeline.analyze_complaint(c.id, c.complaint_text, c.status)

        return ComplaintDetailResponse(
            **base_resp.model_dump(),
            citizen_name=c.citizen_name,
            citizen_contact=c.citizen_contact,
            cluster_id=c.cluster_id,
            status_history=history_items,
            analysis=analysis,
            feedback=feedback_resp,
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

    @classmethod
    async def preview_complaint(
        cls, db: AsyncSession, preview_in: ComplaintPreviewRequest
    ) -> ComplaintPreviewResponse:
        cleaned_text = kannada_pipeline.storage_clean(preview_in.complaint_text)
        from backend.app.nlp.preprocessing.location_extractor import kannada_location_extractor

        extracted = kannada_location_extractor.extract_from_text(cleaned_text)
        ward_val = extracted.ward_name_en if extracted else preview_in.ward
        area_val = extracted.area_en if extracted else preview_in.area

        ai_analysis = ai_pipeline.analyze_complaint(
            complaint_id="preview-draft",
            text=cleaned_text,
            status="submitted",
            ward=ward_val,
            area=area_val,
        )

        dept_code = ai_analysis.department.predicted_class
        dept_res = await db.execute(select(Department).filter(Department.code == dept_code))
        dept_row = dept_res.scalar_one_or_none()

        return ComplaintPreviewResponse(
            department_code=dept_code,
            department_name_en=dept_row.name_en if dept_row else None,
            department_name_kn=dept_row.name_kn if dept_row else None,
            category_code=ai_analysis.category.predicted_class,
            urgency=ai_analysis.urgency.predicted_class,
            urgency_confidence=ai_analysis.urgency.confidence,
            summary_en=ai_analysis.summary.summary_en,
            summary_kn=ai_analysis.summary.summary_kn,
            is_duplicate=ai_analysis.duplicate.is_duplicate,
            cluster_id=ai_analysis.duplicate.cluster_id if ai_analysis.duplicate.is_duplicate else None,
            model_name=ai_analysis.department.model_name,
            extracted_ward=extracted.ward_name_en if extracted else None,
            extracted_area=extracted.area_en if extracted else None,
        )

    @classmethod
    async def get_citizen_summary(
        cls, db: AsyncSession, user_id: int
    ) -> CitizenDashboardSummaryResponse:
        total = await db.scalar(
            select(func.count(Complaint.id)).filter(Complaint.citizen_user_id == user_id)
        ) or 0
        submitted = await db.scalar(
            select(func.count(Complaint.id)).filter(
                Complaint.citizen_user_id == user_id,
                or_(Complaint.status == "submitted", Complaint.status == "registered"),
            )
        ) or 0
        in_progress = await db.scalar(
            select(func.count(Complaint.id)).filter(
                Complaint.citizen_user_id == user_id,
                Complaint.status == "in_progress",
            )
        ) or 0
        resolved = await db.scalar(
            select(func.count(Complaint.id)).filter(
                Complaint.citizen_user_id == user_id,
                or_(Complaint.status == "resolved", Complaint.status == "closed"),
            )
        ) or 0
        critical = await db.scalar(
            select(func.count(Complaint.id)).filter(
                Complaint.citizen_user_id == user_id,
                Complaint.urgency == "critical",
            )
        ) or 0
        return CitizenDashboardSummaryResponse(
            total_complaints=total,
            submitted_complaints=submitted,
            in_progress_complaints=in_progress,
            resolved_complaints=resolved,
            critical_complaints=critical,
        )

    @classmethod
    async def submit_feedback(
        cls,
        db: AsyncSession,
        complaint_id: str,
        feedback_in: ComplaintFeedbackCreate,
        user_id: Optional[int] = None,
    ) -> Tuple[Optional[ComplaintFeedbackResponse], Optional[str]]:
        clean_id = complaint_id.strip()
        if clean_id.upper().startswith("JD-2026-"):
            clean_id = clean_id[8:]

        res = await db.execute(
            select(Complaint)
            .options(selectinload(Complaint.feedback))
            .filter(or_(Complaint.id == clean_id, Complaint.id.ilike(f"{clean_id}%")))
        )
        complaint = res.scalar_one_or_none()
        if not complaint:
            return None, "NOT_FOUND"

        if complaint.status not in ("resolved", "closed"):
            return None, "NOT_RESOLVED"

        if complaint.feedback:
            return None, "ALREADY_SUBMITTED"

        fb = ComplaintFeedback(
            complaint_id=complaint.id,
            user_id=user_id,
            rating=feedback_in.rating,
            comment=feedback_in.comment.strip() if feedback_in.comment else None,
        )
        db.add(fb)
        await db.commit()
        await db.refresh(fb)

        from datetime import timezone
        ts = fb.created_at
        if ts and ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)

        return (
            ComplaintFeedbackResponse(
                id=fb.id,
                complaint_id=fb.complaint_id,
                rating=fb.rating,
                comment=fb.comment,
                created_at=ts,
            ),
            None,
        )

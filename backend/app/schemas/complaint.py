from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ComplaintCreate(BaseModel):
    """Payload for submitting a new grievance in Kannada."""
    complaint_text: str = Field(
        ...,
        min_length=5,
        max_length=5000,
        description="Original citizen grievance text in Kannada"
    )
    language: str = Field(
        default="kn",
        description="ISO 639-1 language code (default 'kn' for Kannada)"
    )
    area: Optional[str] = Field(None, max_length=120, description="Locality or neighborhood name")
    ward: Optional[str] = Field(None, max_length=100, description="Ward number or name")
    address: Optional[str] = Field(None, max_length=500, description="Landmark or street address")
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)
    citizen_name: Optional[str] = Field(None, max_length=120, description="Optional citizen name")
    citizen_contact: Optional[str] = Field(None, max_length=50, description="Optional phone or email")


class ComplaintStatusUpdate(BaseModel):
    """Payload for updating grievance resolution status."""
    status: str = Field(
        ...,
        pattern="^(submitted|in_progress|resolved|rejected)$",
        description="New complaint status: submitted, in_progress, resolved, rejected"
    )
    comment: Optional[str] = Field(None, max_length=1000, description="Optional administrative remarks")


class PredictionStub(BaseModel):
    prediction_type: str
    predicted_class: str
    confidence: float
    model_name: str
    model_version: str


class ComplaintSummaryStub(BaseModel):
    summary_en: Optional[str]
    summary_kn: Optional[str]
    model_name: str
    model_version: str


class DuplicateInfoStub(BaseModel):
    is_duplicate: bool
    duplicate_status: str
    confidence_score: float
    similar_complaint_ids: List[str] = []
    cluster_id: Optional[str] = None


class ComplaintAnalysisResponse(BaseModel):
    """Detailed AI intelligence metadata for a complaint."""
    complaint_id: str
    status: str
    department: PredictionStub
    category: PredictionStub
    urgency: PredictionStub
    duplicate: DuplicateInfoStub
    summary: ComplaintSummaryStub
    note: str = "AI components currently in Phase 3 stub mode."


class StatusHistoryItem(BaseModel):
    id: int
    previous_status: Optional[str]
    new_status: str
    comment: Optional[str]
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ComplaintResponse(BaseModel):
    """Summary view of a complaint."""
    id: str
    tracking_id: Optional[str] = None
    complaint_text: str
    language: str
    department_id: Optional[int] = None
    department_code: Optional[str] = None
    department_name_en: Optional[str] = None
    department_name_kn: Optional[str] = None
    category_id: Optional[int] = None
    category_code: Optional[str] = None
    category_name_en: Optional[str] = None
    category_name_kn: Optional[str] = None
    urgency: str
    status: str
    summary_en: Optional[str] = None
    summary_kn: Optional[str] = None
    area: Optional[str] = None
    ward: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ComplaintDetailResponse(ComplaintResponse):
    """Detailed view including status history and analysis stubs."""
    citizen_name: Optional[str] = None
    citizen_contact: Optional[str] = None
    cluster_id: Optional[str] = None
    status_history: List[StatusHistoryItem] = []
    analysis: Optional[ComplaintAnalysisResponse] = None

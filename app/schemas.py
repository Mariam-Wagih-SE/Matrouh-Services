from datetime import datetime
import re
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


REPORT_STATUSES = {"new", "under_review", "in_progress", "resolved"}
REPORT_PRIORITIES = {"low", "medium", "normal", "high", "urgent"}
AI_PRIORITIES = {"low", "medium", "high", "urgent"}
REPORT_CATEGORIES = {
    "نظافة", "إنارة", "طرق", "مياه", "صرف صحي", "بيئة", "خدمات عامة", "إشغالات", "أخرى",
}
LOCATIONS = {
    "مرسى مطروح", "الحمام", "العلمين", "الضبعة", "النجيلة",
    "سيدي براني", "السلوم", "سيوة",
}
SERVICE_CATEGORIES = {
    "خدمات مدنية", "إدارة محلية", "مرافق", "صحة", "تعليم",
    "طوارئ وأمان", "نقل ومواصلات", "سياحة وخدمات زائر", "خدمات اجتماعية",
}


def validate_source_url(value: str) -> str:
    value = value.strip()
    if value:
        parsed = urlsplit(value)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username
            or parsed.password
        ):
            raise ValueError("رابط المصدر يجب أن يكون عنوان HTTP أو HTTPS صالحًا")
    return value


class ReportCreate(BaseModel):
    citizen_name: str | None = Field(default=None, max_length=120)
    phone: str | None = Field(default=None, max_length=30)
    location_name: str
    category: str
    description: str = Field(min_length=10, max_length=3000)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    @field_validator("location_name")
    @classmethod
    def valid_location(cls, value: str) -> str:
        if value not in LOCATIONS:
            raise ValueError("اختر مدينة أو مركزًا من القائمة")
        return value

    @field_validator("category")
    @classmethod
    def valid_category(cls, value: str) -> str:
        if value not in REPORT_CATEGORIES:
            raise ValueError("فئة البلاغ غير معتمدة")
        return value

    @field_validator("phone")
    @classmethod
    def valid_phone(cls, value: str | None) -> str | None:
        if value and not re.fullmatch(r"\+?[0-9\s-]{6,30}", value):
            raise ValueError("رقم الهاتف غير صالح")
        return value


class ReportPublic(BaseModel):
    tracking_number: str
    location_name: str
    category: str
    status: str
    created_at: datetime
    is_demo: bool

    model_config = ConfigDict(from_attributes=True)


class ReportHistoryPublic(BaseModel):
    status: str
    note: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReportTracking(ReportPublic):
    history: list[ReportHistoryPublic]


class AdminReport(ReportPublic):
    description: str
    image_path: str | None
    priority: str
    assigned_department: str | None
    ai_category: str | None = None
    ai_summary: str | None = None
    ai_priority: str | None = None
    ai_department: str | None = None
    ai_reason: str | None = None
    ai_confidence: float | None = None
    ai_recommended_action: str | None = None
    ai_mode: str | None = None
    ai_status: str | None = None
    ai_approved: bool = False
    ai_review_decision: str | None = None


class AdminNotePublic(BaseModel):
    note: str
    changed_by: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdminReportDetail(AdminReport):
    internal_note: str | None
    internal_notes: list[AdminNotePublic]
    history: list[ReportHistoryPublic]
    ai_reviews: list["AIReviewPublic"]


class AIReviewPublic(BaseModel):
    decision: str
    category: str | None
    priority: str | None
    department: str | None
    note: str
    changed_by: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class StatusUpdate(BaseModel):
    status: str
    note: str = Field(default="", max_length=240)
    priority: str | None = None
    assigned_department: str | None = Field(default=None, max_length=120)
    internal_note: str | None = Field(default=None, max_length=2000)
    ai_approved: bool | None = None

    @field_validator("status")
    @classmethod
    def valid_status(cls, value: str) -> str:
        if value not in REPORT_STATUSES:
            raise ValueError("حالة البلاغ غير معتمدة")
        return value

    @field_validator("priority")
    @classmethod
    def valid_priority(cls, value: str | None) -> str | None:
        if value is not None and value not in REPORT_PRIORITIES:
            raise ValueError("أولوية البلاغ غير معتمدة")
        return value


class AIReviewInput(BaseModel):
    decision: str
    category: str | None = Field(default=None, max_length=80)
    priority: str | None = None
    department: str | None = Field(default=None, max_length=120)
    note: str = Field(default="", max_length=500)

    @field_validator("decision")
    @classmethod
    def valid_decision(cls, value: str) -> str:
        if value not in {"accepted", "rejected", "manual"}:
            raise ValueError("قرار المراجعة غير معتمد")
        return value

    @field_validator("category")
    @classmethod
    def valid_category(cls, value: str | None) -> str | None:
        if value is not None and value not in REPORT_CATEGORIES:
            raise ValueError("فئة البلاغ غير معتمدة")
        return value

    @field_validator("priority")
    @classmethod
    def valid_priority(cls, value: str | None) -> str | None:
        if value is not None and value not in REPORT_PRIORITIES:
            raise ValueError("أولوية البلاغ غير معتمدة")
        return value

    @field_validator("department")
    @classmethod
    def department_is_not_blank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("أدخل الجهة المختصة")
        return value

    @model_validator(mode="after")
    def manual_review_has_values(self) -> "AIReviewInput":
        if self.decision == "manual" and (
            self.category is None or self.priority is None or self.department is None
        ):
            raise ValueError("أدخل الفئة والأولوية والجهة عند الحفظ اليدوي")
        return self


class ServiceInput(BaseModel):
    title: str = Field(min_length=3, max_length=180)
    category: str
    description: str = Field(min_length=3, max_length=3000)
    required_documents: list[str] = Field(default_factory=list, max_length=30)
    application_steps: list[str] = Field(default_factory=list, max_length=30)
    office: str = Field(default="", max_length=240)
    contact: str = Field(default="", max_length=120)
    working_hours: str = Field(default="", max_length=120)
    official_source: str = Field(default="", max_length=500)
    is_verified: bool = False
    is_demo: bool = True

    @field_validator("category")
    @classmethod
    def valid_category(cls, value: str) -> str:
        if value not in SERVICE_CATEGORIES:
            raise ValueError("فئة الخدمة غير معتمدة")
        return value

    @field_validator("official_source")
    @classmethod
    def valid_source_url(cls, value: str) -> str:
        return validate_source_url(value)

    @model_validator(mode="after")
    def verified_service_has_source(self) -> "ServiceInput":
        if self.is_verified and not self.official_source:
            raise ValueError("أضف رابط مصدر رسمي قبل اعتماد الخدمة")
        if not self.is_verified:
            self.is_demo = True
        return self


class ServicePublic(ServiceInput):
    id: int
    model_config = ConfigDict(from_attributes=True)


class LoginInput(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=200)


class ChatInput(BaseModel):
    question: str = Field(min_length=2, max_length=1000)


class PlacePublic(BaseModel):
    id: int
    name: str
    category: str
    location_name: str
    description: str
    highlights: list[str]
    facilities: list[str]
    best_time: str
    official_source: str
    is_verified: bool
    is_demo: bool
    latitude: float | None
    longitude: float | None
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class PlaceInput(BaseModel):
    name: str = Field(min_length=3, max_length=180)
    category: str = Field(min_length=2, max_length=80)
    location_name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=3, max_length=5000)
    highlights: list[str] = Field(default_factory=list, max_length=30)
    facilities: list[str] = Field(default_factory=list, max_length=30)
    best_time: str = Field(default="", max_length=180)
    official_source: str = Field(default="", max_length=500)
    is_verified: bool = False
    is_demo: bool = True
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    @field_validator("official_source")
    @classmethod
    def valid_source_url(cls, value: str) -> str:
        return validate_source_url(value)

    @model_validator(mode="after")
    def verified_place_has_source(self) -> "PlaceInput":
        if self.is_verified and not self.official_source:
            raise ValueError("أضف رابط مصدر رسمي قبل اعتماد المكان")
        if not self.is_verified:
            self.is_demo = True
        return self

import logging
import secrets
import csv
from datetime import date, datetime, time, timedelta, timezone
from contextlib import asynccontextmanager
from io import BytesIO, StringIO
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError
from sqlalchemy import func, inspect, or_, text
from sqlalchemy.orm import Session

from app.ai_service import analyze_report, answer_question, find_related_reports
from app.auth import create_access_token, require_admin, verify_password
from app.config import BASE_DIR, settings
from app.database import Base, engine, get_db
from app.models import Place, Report, ReportAIReview, ReportInternalNote, ReportStatusHistory, Service, User
from app.schemas import (
    AIReviewInput,
    AdminReportDetail,
    ChatInput,
    LoginInput,
    PlacePublic,
    PlaceInput,
    ReportCreate,
    ReportPublic,
    ReportTracking,
    ServiceInput,
    ServicePublic,
    StatusUpdate,
)
from app.seed import seed_database


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
Image.MAX_IMAGE_PIXELS = 20_000_000
ALLOWED_IMAGE_FORMATS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    migrate_existing_reports()
    migrate_existing_services()
    migrate_existing_places()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    with Session(engine) as db:
        seed_database(db)
    yield


app = FastAPI(
    title="خدمات مطروح — API تجريبي",
    description="واجهة API لمنصة عرض غير رسمية. لا تُرسل البلاغات إلى الجهات الحكومية.",
    version="1.0.0",
    lifespan=lifespan,
)
static_dir = BASE_DIR / "static"
static_dir.mkdir(parents=True, exist_ok=True)
settings.upload_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")


def migrate_existing_reports() -> None:
    columns = {column["name"] for column in inspect(engine).get_columns("reports")}
    additions = {
        "priority": "VARCHAR(20) NOT NULL DEFAULT 'normal'",
        "assigned_department": "VARCHAR(120)",
        "internal_note": "TEXT",
        "ai_category": "VARCHAR(80)",
        "ai_summary": "TEXT",
        "ai_priority": "VARCHAR(20)",
        "ai_department": "VARCHAR(120)",
        "ai_reason": "TEXT",
        "ai_confidence": "FLOAT",
        "ai_recommended_action": "TEXT",
        "ai_mode": "VARCHAR(30)",
        "ai_status": "VARCHAR(30)",
        "ai_approved": "BOOLEAN NOT NULL DEFAULT 0",
        "ai_review_decision": "VARCHAR(30)",
    }
    with engine.begin() as connection:
        for column, definition in additions.items():
            if column not in columns:
                connection.execute(text(f"ALTER TABLE reports ADD COLUMN {column} {definition}"))


def migrate_existing_services() -> None:
    columns = {column["name"] for column in inspect(engine).get_columns("services")}
    additions = {
        "official_source": "VARCHAR(500) NOT NULL DEFAULT ''",
        "updated_at": "DATETIME",
    }
    with engine.begin() as connection:
        for column, definition in additions.items():
            if column not in columns:
                connection.execute(text(f"ALTER TABLE services ADD COLUMN {column} {definition}"))


def migrate_existing_places() -> None:
    columns = {column["name"] for column in inspect(engine).get_columns("places")}
    additions = {"created_at": "DATETIME", "updated_at": "DATETIME"}
    with engine.begin() as connection:
        for column, definition in additions.items():
            if column not in columns:
                connection.execute(text(f"ALTER TABLE places ADD COLUMN {column} {definition}"))


def filtered_reports(
    db: Session,
    search: str = "",
    category: str = "",
    location: str = "",
    report_status: str = "",
    priority: str = "",
    date_from: date | None = None,
    date_to: date | None = None,
):
    query = db.query(Report)
    if search:
        query = query.filter(
            or_(
                Report.tracking_number.contains(search.upper()),
                Report.description.contains(search),
            )
        )
    if category:
        query = query.filter(Report.category == category)
    if location:
        query = query.filter(Report.location_name == location)
    if report_status:
        query = query.filter(Report.status == report_status)
    if priority:
        query = query.filter(Report.priority == priority)
    if date_from:
        query = query.filter(Report.created_at >= datetime.combine(date_from, time.min))
    if date_to:
        query = query.filter(Report.created_at < datetime.combine(date_to + timedelta(days=1), time.min))
    return query


@app.get("/", include_in_schema=False)
def homepage():
    return FileResponse(static_dir / "index.html")


@app.get("/api/health")
def health():
    return {"status": "ok", "prototype": True}


@app.get("/api/community/insights")
def community_insights(db: Session = Depends(get_db)):
    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=30)
    reports = db.query(Report).filter(Report.created_at >= cutoff)
    total = reports.count()
    has_demo_data = reports.filter(Report.is_demo.is_(True)).first() is not None
    by_location = reports.with_entities(
        Report.location_name, func.count(Report.id).label("count")
    ).group_by(Report.location_name).all()
    unresolved_by_location = dict(
        reports.filter(Report.status != "resolved")
        .with_entities(Report.location_name, func.count(Report.id))
        .group_by(Report.location_name)
        .all()
    )
    return {
        "window_days": 30,
        "total": total,
        "open": reports.filter(Report.status != "resolved").count(),
        "resolved": reports.filter(Report.status == "resolved").count(),
        "by_location": [
            {"name": name, "count": count, "unresolved": unresolved_by_location.get(name, 0)}
            for name, count in sorted(by_location, key=lambda row: row[1], reverse=True)
        ],
        "by_location_category": [
            {"location": location_name, "category": category_name, "count": count}
            for location_name, category_name, count in reports.with_entities(
                Report.location_name, Report.category, func.count(Report.id)
            ).group_by(Report.location_name, Report.category).all()
        ],
        "by_category": [
            {"name": name, "count": count}
            for name, count in reports.with_entities(Report.category, func.count(Report.id))
            .group_by(Report.category).order_by(func.count(Report.id).desc()).all()
        ],
        "data_is_demo": has_demo_data or total == 0,
    }


@app.get("/api/services", response_model=list[ServicePublic])
def list_services(
    search: str = Query(default="", max_length=100),
    category: str = Query(default="", max_length=80),
    db: Session = Depends(get_db),
):
    query = db.query(Service)
    if search:
        query = query.filter(or_(Service.title.contains(search), Service.description.contains(search)))
    if category:
        query = query.filter(Service.category == category)
    return query.order_by(Service.id).all()


@app.get("/api/places", response_model=list[PlacePublic])
def list_places(
    search: str = Query(default="", max_length=100),
    category: str = Query(default="", max_length=80),
    location: str = Query(default="", max_length=100),
    db: Session = Depends(get_db),
):
    query = db.query(Place)
    if search:
        query = query.filter(or_(Place.name.contains(search), Place.description.contains(search)))
    if category:
        if category == "شواطئ":
            query = query.filter(or_(Place.category == "شواطئ", Place.category == "شواطئ ومعالم"))
        else:
            query = query.filter(Place.category == category)
    if location:
        query = query.filter(Place.location_name == location)
    return query.order_by(Place.location_name, Place.name).all()


@app.get("/api/places/{place_id}", response_model=PlacePublic)
def get_place(place_id: int, db: Session = Depends(get_db)):
    place = db.query(Place).filter(Place.id == place_id).first()
    if place is None:
        raise HTTPException(status_code=404, detail="المكان غير موجود")
    return place


@app.post("/api/chat")
async def chat(payload: ChatInput, db: Session = Depends(get_db)):
    try:
        return await answer_question(payload.question, db)
    except httpx.HTTPError as exc:
        logger.exception("AI provider request failed")
        raise HTTPException(status_code=502, detail="تعذر الاتصال بمزود المساعد. حاول لاحقًا.") from exc
    except RuntimeError as exc:
        logger.exception("AI provider returned an invalid response")
        raise HTTPException(status_code=502, detail="تعذر معالجة إجابة المساعد.") from exc

@app.post("/api/reports", response_model=ReportPublic, status_code=status.HTTP_201_CREATED)
async def create_report(
    payload: str = Form(...),
    image: UploadFile | None = File(default=None),
    db: Session = Depends(get_db),
):
    import json
    from pydantic import ValidationError

    try:
        report_data = ReportCreate.model_validate(json.loads(payload))
    except (json.JSONDecodeError, ValidationError) as exc:
        raise HTTPException(status_code=422, detail="راجع بيانات البلاغ المدخلة") from exc

    image_path = None
    if image is not None and image.filename:
        contents = await image.read(settings.max_upload_bytes + 1)
        if len(contents) > settings.max_upload_bytes:
            raise HTTPException(status_code=413, detail="حجم الصورة يتجاوز الحد المسموح (5 ميجابايت)")
        try:
            detected = Image.open(BytesIO(contents))
            image_format = detected.format
            detected.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
            raise HTTPException(status_code=415, detail="الملف المرفق ليس صورة صالحة") from exc
        if image_format not in ALLOWED_IMAGE_FORMATS:
            raise HTTPException(status_code=415, detail="الصيغ المدعومة: JPEG وPNG وWEBP")
        filename = f"{secrets.token_hex(16)}{ALLOWED_IMAGE_FORMATS[image_format]}"
        (settings.upload_dir / filename).write_bytes(contents)
        image_path = filename

    suggestion = await analyze_report(report_data.description, report_data.category)
    report = Report(
        tracking_number=f"MTR-{secrets.token_hex(5).upper()}",
        citizen_name=report_data.citizen_name,
        phone=report_data.phone,
        location_name=report_data.location_name,
        category=report_data.category,
        description=report_data.description,
        image_path=image_path,
        latitude=report_data.latitude,
        longitude=report_data.longitude,
        status="new",
        is_demo=True,
        ai_category=suggestion["category"],
        ai_summary=suggestion["summary"],
        ai_priority=suggestion["priority"],
        ai_department=suggestion["department"],
        ai_reason=suggestion["reason"],
        ai_confidence=suggestion["confidence"],
        ai_recommended_action=suggestion["recommended_action"],
        ai_mode=suggestion["mode"],
        ai_status=suggestion["status"],
        ai_approved=False,
    )
    report.history.append(ReportStatusHistory(status="new", note="تم تسجيل البلاغ التجريبي"))
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@app.get("/api/reports/{tracking_number}", response_model=ReportTracking)
def track_report(tracking_number: str, db: Session = Depends(get_db)):
    report = db.query(Report).filter(Report.tracking_number == tracking_number.upper()).first()
    if report is None:
        raise HTTPException(status_code=404, detail="لم يتم العثور على رقم التتبع")
    return report


@app.post("/api/admin/login")
def admin_login(payload: LoginInput, db: Session = Depends(get_db)):
    if not settings.secret_key:
        raise HTTPException(status_code=503, detail="إعداد SECRET_KEY مطلوب لتفعيل لوحة الإدارة")
    user = db.query(User).filter(User.username == payload.username, User.is_active.is_(True)).first()
    if user is None or user.role != "admin" or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="اسم المستخدم أو كلمة المرور غير صحيحة")
    return {"access_token": create_access_token(user.username, user.role), "token_type": "bearer"}


@app.get("/api/admin/overview")
def admin_overview(
    category: str = Query(default="", max_length=80),
    location: str = Query(default="", max_length=100),
    report_status: str = Query(default="", alias="status", max_length=30),
    priority: str = Query(default="", max_length=20),
    date_from: date | None = None,
    date_to: date | None = None,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if priority and priority not in {"low", "medium", "normal", "high", "urgent"}:
        raise HTTPException(status_code=422, detail="أولوية البلاغ غير معتمدة")
    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=422, detail="تاريخ البداية يجب ألا يتجاوز تاريخ النهاية")
    reports = filtered_reports(
        db, category=category, location=location, report_status=report_status,
        priority=priority, date_from=date_from, date_to=date_to,
    )
    counts = {
        "total": reports.count(),
        "new": reports.filter(Report.status == "new").count(),
        "under_review": reports.filter(Report.status == "under_review").count(),
        "in_progress": reports.filter(Report.status == "in_progress").count(),
        "resolved": reports.filter(Report.status == "resolved").count(),
    }
    monthly_rows = reports.with_entities(Report.created_at).order_by(Report.created_at.asc()).all()
    monthly: dict[str, int] = {}
    for (created_at,) in monthly_rows:
        if created_at:
            key = created_at.strftime("%Y-%m")
            monthly[key] = monthly.get(key, 0) + 1

    unresolved = (
        reports.with_entities(
            Report.location_name,
            Report.category,
            func.count(Report.id).label("count"),
        )
        .filter(Report.status != "resolved")
        .group_by(Report.location_name, Report.category)
        .having(func.count(Report.id) >= 1)
        .order_by(func.count(Report.id).desc())
        .limit(10)
        .all()
    )
    repeated = (
        reports.with_entities(
            Report.location_name,
            Report.category,
            func.count(Report.id).label("count"),
        )
        .filter(Report.status != "resolved")
        .group_by(Report.location_name, Report.category)
        .having(func.count(Report.id) >= 2)
        .order_by(func.count(Report.id).desc())
        .limit(10)
        .all()
    )
    map_points = [
        {
            "tracking_number": report.tracking_number,
            "category": report.category,
            "status": report.status,
            "priority": report.priority,
            "latitude": report.latitude,
            "longitude": report.longitude,
        }
        for report in reports.filter(
            Report.latitude.is_not(None),
            Report.longitude.is_not(None),
        ).order_by(Report.created_at.desc()).limit(500).all()
    ]
    return {
        "reports": counts,
        "services": db.query(func.count(Service.id)).scalar() or 0,
        "by_location": [
            {
                "name": name,
                "count": count,
                "unresolved": reports.filter(Report.location_name == name, Report.status != "resolved").count(),
            }
            for name, count in reports.with_entities(Report.location_name, func.count(Report.id))
            .group_by(Report.location_name).order_by(func.count(Report.id).desc()).all()
        ],
        "by_category": [
            {"name": name, "count": count}
            for name, count in reports.with_entities(Report.category, func.count(Report.id))
            .group_by(Report.category).order_by(func.count(Report.id).desc()).all()
        ],
        "monthly_trends": [
            {"month": month, "count": count}
            for month, count in sorted(monthly.items())
        ],
        "unresolved_by_area": [
            {"location": location_name, "category": category_name, "count": count}
            for location_name, category_name, count in unresolved
        ],
        "repeated_areas": [
            {"location": location, "category": category, "count": count}
            for location, category, count in repeated
        ],
        "map_points": map_points,
        "data_is_demo": reports.filter(Report.is_demo.is_(True)).first() is not None,
        "filters": {
            "category": category,
            "location": location,
            "status": report_status,
            "priority": priority,
            "date_from": date_from.isoformat() if date_from else None,
            "date_to": date_to.isoformat() if date_to else None,
        },
    }


@app.get("/api/admin/reports", response_model=list[AdminReportDetail])
def admin_reports(
    search: str = Query(default="", max_length=100),
    category: str = Query(default="", max_length=80),
    location: str = Query(default="", max_length=100),
    report_status: str = Query(default="", alias="status", max_length=30),
    priority: str = Query(default="", max_length=20),
    date_from: date | None = None,
    date_to: date | None = None,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if priority and priority not in {"low", "medium", "normal", "high", "urgent"}:
        raise HTTPException(status_code=422, detail="أولوية البلاغ غير معتمدة")
    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=422, detail="تاريخ البداية يجب ألا يتجاوز تاريخ النهاية")
    return filtered_reports(db, search, category, location, report_status, priority, date_from, date_to).order_by(
        Report.created_at.desc()
    ).limit(200).all()


@app.get("/api/admin/reports/{tracking_number}/related")
async def admin_related_reports(
    tracking_number: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    report = db.query(Report).filter(Report.tracking_number == tracking_number.upper()).first()
    if report is None:
        raise HTTPException(status_code=404, detail="لم يتم العثور على البلاغ")
    return await find_related_reports(report, db)


@app.patch("/api/admin/reports/{tracking_number}/analysis", response_model=AdminReportDetail)
def review_report_analysis(
    tracking_number: str,
    payload: AIReviewInput,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    report = db.query(Report).filter(Report.tracking_number == tracking_number.upper()).first()
    if report is None:
        raise HTTPException(status_code=404, detail="لم يتم العثور على البلاغ")
    if payload.decision == "accepted":
        if not report.ai_category or not report.ai_priority or not report.ai_department:
            raise HTTPException(status_code=409, detail="لا توجد اقتراحات مكتملة لاعتمادها")
        report.category = report.ai_category
        report.priority = report.ai_priority
        report.assigned_department = report.ai_department
    elif payload.decision == "manual":
        report.category = payload.category
        report.priority = payload.priority
        report.assigned_department = payload.department.strip()
    report.ai_approved = payload.decision == "accepted"
    report.ai_review_decision = payload.decision
    db.add(ReportAIReview(
        report_id=report.id,
        decision=payload.decision,
        category=report.category,
        priority=report.priority,
        department=report.assigned_department,
        note=payload.note.strip(),
        changed_by=user.username,
    ))
    db.commit()
    db.refresh(report)
    return report


@app.get("/api/admin/reports/{tracking_number}/image")
def admin_report_image(
    tracking_number: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    report = db.query(Report).filter(Report.tracking_number == tracking_number.upper()).first()
    if report is None or not report.image_path:
        raise HTTPException(status_code=404, detail="لا توجد صورة مرفقة لهذا البلاغ")
    filename = Path(report.image_path)
    media_types = {".jpg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
    if filename.name != report.image_path or filename.suffix.lower() not in media_types:
        raise HTTPException(status_code=404, detail="الصورة المرفقة غير متاحة")
    image_path = settings.upload_dir / filename.name
    if not image_path.is_file():
        raise HTTPException(status_code=404, detail="الصورة المرفقة غير متاحة")
    return FileResponse(
        image_path,
        media_type=media_types[filename.suffix.lower()],
        headers={"Cache-Control": "private, no-store"},
    )


@app.get("/api/admin/reports/export.csv")
def export_reports(
    search: str = Query(default="", max_length=100),
    category: str = Query(default="", max_length=80),
    location: str = Query(default="", max_length=100),
    report_status: str = Query(default="", alias="status", max_length=30),
    priority: str = Query(default="", max_length=20),
    date_from: date | None = None,
    date_to: date | None = None,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if priority and priority not in {"low", "medium", "normal", "high", "urgent"}:
        raise HTTPException(status_code=422, detail="أولوية البلاغ غير معتمدة")
    if date_from and date_to and date_from > date_to:
        raise HTTPException(status_code=422, detail="تاريخ البداية يجب ألا يتجاوز تاريخ النهاية")
    reports = filtered_reports(db, search, category, location, report_status, priority, date_from, date_to).order_by(
        Report.created_at.desc()
    ).limit(5000).all()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["رقم المتابعة", "المركز", "الفئة", "الحالة", "الأولوية", "جهة المتابعة", "تاريخ التسجيل"])
    for report in reports:
        writer.writerow([
            *[
                csv_safe(value)
                for value in (
                    report.tracking_number,
                    report.location_name,
                    report.category,
                    report.status,
                    report.priority,
                    report.assigned_department,
                    report.created_at.isoformat() if report.created_at else "",
                )
            ]
        ])
    csv_content = "\ufeff" + output.getvalue()
    return Response(
        content=csv_content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="matrouh-reports-summary.csv"'},
    )


def csv_safe(value: str | None) -> str:
    text_value = value or ""
    if text_value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text_value
    return text_value


@app.patch("/api/admin/reports/{tracking_number}/status", response_model=AdminReportDetail)
def update_report_status(
    tracking_number: str,
    payload: StatusUpdate,
    user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    report = db.query(Report).filter(Report.tracking_number == tracking_number.upper()).first()
    if report is None:
        raise HTTPException(status_code=404, detail="لم يتم العثور على البلاغ")
    if report.status != payload.status or payload.note:
        report.status = payload.status
        report.history.append(
            ReportStatusHistory(status=payload.status, note=payload.note or "تحديث الحالة", changed_by=user.username)
        )
    if payload.priority is not None:
        report.priority = payload.priority
    if payload.assigned_department is not None:
        report.assigned_department = payload.assigned_department.strip() or None
    if payload.ai_approved is not None:
        report.ai_review_decision = "accepted" if payload.ai_approved else "rejected"
        report.ai_approved = payload.ai_approved
        db.add(ReportAIReview(
            report_id=report.id,
            decision=report.ai_review_decision,
            category=report.category,
            priority=report.priority,
            department=report.assigned_department,
            note="تم حفظ القرار من واجهة متابعة الحالة",
            changed_by=user.username,
        ))
    if payload.internal_note and payload.internal_note.strip():
        report.internal_note = payload.internal_note.strip()
        db.add(
            ReportInternalNote(
                report_id=report.id, note=payload.internal_note.strip(), changed_by=user.username
            )
        )
    db.commit()
    db.refresh(report)
    return report


@app.get("/api/admin/services", response_model=list[ServicePublic])
def admin_services(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(Service).order_by(Service.id).all()


@app.post("/api/admin/services", response_model=ServicePublic, status_code=status.HTTP_201_CREATED)
def add_service(
    payload: ServiceInput,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    service = Service(**payload.model_dump())
    db.add(service)
    db.commit()
    db.refresh(service)
    return service


@app.get("/api/admin/places", response_model=list[PlacePublic])
def admin_places(_: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(Place).order_by(Place.location_name, Place.name).all()


@app.post("/api/admin/places", response_model=PlacePublic, status_code=status.HTTP_201_CREATED)
def add_place(
    payload: PlaceInput,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    place = Place(**payload.model_dump())
    db.add(place)
    db.commit()
    db.refresh(place)
    return place


@app.put("/api/admin/places/{place_id}", response_model=PlacePublic)
def edit_place(
    place_id: int,
    payload: PlaceInput,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    place = db.query(Place).filter(Place.id == place_id).first()
    if place is None:
        raise HTTPException(status_code=404, detail="المكان غير موجود")
    for key, value in payload.model_dump().items():
        setattr(place, key, value)
    db.commit()
    db.refresh(place)
    return place


@app.put("/api/admin/services/{service_id}", response_model=ServicePublic)
def edit_service(
    service_id: int,
    payload: ServiceInput,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    service = db.query(Service).filter(Service.id == service_id).first()
    if service is None:
        raise HTTPException(status_code=404, detail="الخدمة غير موجودة")
    for key, value in payload.model_dump().items():
        setattr(service, key, value)
    db.commit()
    db.refresh(service)
    return service

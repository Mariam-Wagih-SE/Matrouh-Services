import json
import logging
import math
import re
import unicodedata
from difflib import SequenceMatcher
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel, Field, ValidationError, field_validator
from app.config import settings
from app.schemas import AI_PRIORITIES, REPORT_CATEGORIES


logger = logging.getLogger(__name__)

KNOWLEDGE_BASE = [
    {
        "keywords": ("نسخة تجريبية", "تجريبي", "حقيقية", "المحافظة"),
        "answer": (
            "هذه منصة عرض تجريبية غير تابعة رسميًا لمحافظة مطروح. "
            "البلاغات والبيانات هنا لا تُرسل إلى أي جهة حكومية."
        ),
    },
    {
        "keywords": ("تتبع", "رقم البلاغ", "حالة البلاغ", "البلاغ", "بلاغي", "بلاغك", "شكوى", "شكاوى"),
        "answer": (
            "يمكنك تسجيل بلاغ تجريبي عبر النموذج ثم استخدام رقم التتبع الذي يظهر لك "
            "لمعرفة حالته في هذه المنصة. لا يصل البلاغ إلى المحافظة."
        ),
    },
    {
        "keywords": ("بيانات", "خصوصية", "رقم الهاتف"),
        "answer": (
            "إدخال الاسم ورقم الهاتف اختياري في النموذج التجريبي. تجنب إدخال بيانات "
            "شخصية أو حساسة؛ هذه المنصة ليست قناة حكومية رسمية."
        ),
    },
    {
        "keywords": ("سياحة", "زائر", "شاطئ", "سيوة", "العلمين"),
        "answer": (
            "تستطيع تصفح دليل الأماكن والخريطة لاكتشاف الوجهات المسجلة. "
            "تفاصيل المرافق ومواعيد الزيارة غير مدرجة لكل المواقع؛ راجع المصدر الرسمي الظاهر في صفحة المكان "
            "قبل التخطيط للزيارة."
        ),
    },
    {
        "keywords": ("مواصلات", "قطار", "موقف", "اتوبيس", "أتوبيس"),
        "answer": (
            "تعتمد تفاصيل مواعيد القطارات والحافلات والمسافات على الجهات التشغيلية والفترات الموسمية. "
            "لم تُدرج بيانات تشغيلية حاليًا في الدليل؛ راجع الناقل أو الجهة المختصة مباشرة."
        ),
    },
]

UNAVAILABLE = (
    "لا تتوفر لديّ تفاصيل مسجلة عن هذا الإجراء ضمن قاعدة المعرفة الحالية. "
    "يرجى الرجوع إلى القنوات الرسمية لمحافظة مطروح قبل اتخاذ أي إجراء."
)

CATEGORY_KEYWORDS = {
    "نظافة": ("قمامة", "نفايات", "زبالة", "مخلفات", "حاوية", "تراكم القمامة"),
    "إنارة": ("إنارة", "اناره", "عمود", "كشاف", "ضوء", "إضاءة", "اضاءة", "مصباح", "لمبة", "مظلم"),
    "طرق": ("طريق", "حفرة", "شارع", "رصف", "أسفلت", "اسفلت", "رصيف"),
    "مياه": ("مياه", "ماء", "ماسورة", "تسرب", "انقطاع المياه", "ضعف المياه"),
    "صرف صحي": ("صرف صحي", "مجاري", "طفح", "بالوعة", "مياه الصرف"),
    "بيئة": ("تلوث", "بيئة", "دخان", "روائح", "نفوق", "تسرب زيت"),
    "خدمات عامة": ("خدمة عامة", "مرفق", "مبنى", "مكتب", "معاملة", "إجراء"),
    "إشغالات": ("إشغال", "عشوائي", "بائع", "حاجز", "تعدي", "تعدٍ"),
}

DEPARTMENTS = {
    "نظافة": "وحدة النظافة المحلية",
    "إنارة": "قسم الإنارة والكهرباء",
    "طرق": "قسم الطرق والرصف",
    "مياه": "قطاع المياه",
    "صرف صحي": "قطاع الصرف الصحي",
    "بيئة": "الإدارة المختصة بشؤون البيئة",
    "خدمات عامة": "الإدارة المحلية المختصة",
    "إشغالات": "الوحدة المحلية والإشغالات",
    "أخرى": "الإدارة المختصة",
}

PRIORITY_LABELS = {"low": "منخفضة", "medium": "متوسطة", "high": "مرتفعة", "urgent": "عاجلة"}
PRIORITY_TRIGGERS = {
    "urgent": ("حريق", "انهيار", "غاز", "غرق", "تماس كهربائي", "صعق", "إصابة", "حادث", "خطر مباشر"),
    "high": ("خطير", "خطر", "حفرة كبيرة", "انقطاع", "متوقف", "مظلم", "ظلام", "ضعف المياه"),
    "medium": ("تراكم", "متكرر", "تسرب", "كسر", "عطل", "قمامة", "حفرة"),
}


class AnalysisResponse(BaseModel):
    category: str
    priority: str
    department: str = Field(min_length=2, max_length=120)
    summary: str = Field(min_length=8, max_length=300)
    reason: str = Field(min_length=8, max_length=500)
    confidence: float = Field(ge=0, le=1)
    recommended_action: str = Field(min_length=3, max_length=500)

    @field_validator("category")
    @classmethod
    def category_is_supported(cls, value: str) -> str:
        if value not in REPORT_CATEGORIES:
            raise ValueError("Unsupported complaint category")
        return value

    @field_validator("priority")
    @classmethod
    def priority_is_supported(cls, value: str) -> str:
        if value not in AI_PRIORITIES:
            raise ValueError("Unsupported complaint priority")
        return value

    @field_validator("department")
    @classmethod
    def department_is_supported(cls, value: str) -> str:
        if value not in DEPARTMENTS.values():
            raise ValueError("Unsupported department")
        return value


def sanitize_for_external_ai(value: str) -> str:
    value = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[بريد محذوف]", value)
    value = re.sub(r"(?<!\w)(?:\+?20)?[\s()-]*(?:0?1[0125])[\d\s()-]{7,}(?!\w)", "[هاتف محذوف]", value)
    value = re.sub(r"(?<!\w)\+?\d[\d\s().-]{6,}\d(?!\w)", "[رقم محذوف]", value)
    value = re.sub(
        r"(?:اسمي|اسم المواطن|الاسم|رقم قومي|الرقم القومي|رقم البطاقة|العنوان|عنواني|عنوان المنزل|my name is|national id)\s*[:：]?\s*[^،,؛;.!?\n]{2,100}",
        "[بيانات شخصية محذوفة]",
        value,
    )
    return value[:3000]


def retrieve_answer(question: str) -> str | None:
    normalized = question.casefold()
    for item in KNOWLEDGE_BASE:
        if any(keyword in normalized for keyword in item["keywords"]):
            return item["answer"]
    return None


def _approved_context(db, question: str) -> tuple[str | None, list[dict[str, str | None]]]:
    return _catalog_context(db, question)


def build_database_context(db, question: str) -> str | None:
    return _approved_context(db, question)[0]


def _normalize_arabic(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    text = re.sub(r"[\u064b-\u065f\u0670]", "", text)
    return text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"}))


def _assistant_tokens(text: str) -> set[str]:
    stop_words = {
        "ما", "ماذا", "ايه", "إيه", "هل", "كيف", "ازاي", "فين", "اين", "متى",
        "من", "في", "عن", "على", "الي", "الى", "مع", "ده", "دي", "دا", "هذا",
        "هذه", "انا", "عايز", "عايزة", "محتاج", "محتاجة", "ممكن", "لو", "سمحت",
        "تفاصيل", "معلومات", "الخدمات", "خدمات", "خدمة", "خدمه", "الخدمه", "دليل", "المنصة", "المنصه",
        "الاماكن", "اماكن",
        "الموقع", "الموجودة", "الموجود", "الموجوده", "الموجود", "المتاح",
        "المتاحة", "المتاحه", "المسجلة", "المسجله", "عندكم", "كل", "غير",
        "رقم", "هاتف",
    }
    return {
        token
        for token in re.findall(r"[a-z0-9\u0621-\u064a]+", _normalize_arabic(text))
        if len(token) > 1 and token not in stop_words
    }


def _catalog_context(db, question: str) -> tuple[str | None, list[dict[str, str | None]]]:
    from app.models import Place, Service

    normalized_question = _normalize_arabic(question)
    query_tokens = _assistant_tokens(question)
    service_intent = any(term in normalized_question for term in ("خدمه", "خدمات", "دليل الخدمات", "معامله", "ترخيص"))
    place_intent = any(term in normalized_question for term in (
        "مكان", "اماكن", "شاطي", "شاطئ", "واحه", "مستشفي", "مستشفى", "عياده",
        "معلم", "زياره", "سياحه",
    ))
    locations = ("مرسى مطروح", "الحمام", "العلمين", "الضبعة", "النجيلة", "سيدي براني", "السلوم", "سيوة")
    requested_location = next(
        (location for location in locations if _normalize_arabic(location) in normalized_question),
        None,
    )

    services = db.query(Service).order_by(Service.id).limit(200).all() if service_intent or query_tokens else []
    places = db.query(Place).order_by(Place.id).limit(200).all() if place_intent or requested_location or query_tokens else []
    services = [
        item for item in services
        if item.is_verified and not item.is_demo and urlsplit(item.official_source or "").scheme in {"http", "https"}
    ]
    places = [
        item for item in places
        if item.is_verified and not item.is_demo and urlsplit(item.official_source or "").scheme in {"http", "https"}
    ]

    def rank(record, text: str) -> tuple[int, float]:
        tokens = _assistant_tokens(text)
        overlap = len(query_tokens & tokens)
        location_match = bool(requested_location and getattr(record, "location_name", None) == requested_location)
        return (int(location_match), overlap / max(1, len(query_tokens)))

    selected: list[tuple[str, object]] = []
    broad_query = not query_tokens
    if service_intent and broad_query:
        selected.extend(("service", item) for item in services[:12])
    else:
        service_matches = [
            item for item in services
            if (score := rank(
                item,
                " ".join([
                    item.title, item.category, item.description,
                    *(item.required_documents or []), *(item.application_steps or []),
                    item.office or "",
                ]),
            ))[0] or score[1] >= 0.2
        ]
        service_matches.sort(
            key=lambda item: rank(item, " ".join([item.title, item.category, item.description, item.office or ""])),
            reverse=True,
        )
        selected.extend(("service", item) for item in service_matches[:3])

    if place_intent and (broad_query or (requested_location and query_tokens <= _assistant_tokens(requested_location))):
        if requested_location:
            places = [item for item in places if item.location_name == requested_location]
        selected.extend(("place", item) for item in places[:8])
    else:
        place_matches = [
            item for item in places
            if (score := rank(
                item,
                " ".join([
                    item.name, item.category, item.location_name, item.description,
                    *(item.highlights or []), *(item.facilities or []), item.best_time or "",
                ]),
            ))[0] or score[1] >= 0.2
        ]
        place_matches.sort(
            key=lambda item: rank(
                item,
                " ".join([item.name, item.category, item.location_name, item.description]),
            ),
            reverse=True,
        )
        selected.extend(("place", item) for item in place_matches[:3])

    if not selected:
        return None, []

    details: list[str] = []
    sources: list[dict[str, str | None]] = []
    for kind, item in selected:
        if kind == "service":
            details.append(
                f"{item.title} (الفئة: {item.category}). "
                f"الوصف: {item.description}. "
                f"المستندات المسجلة: {', '.join(item.required_documents or []) or 'غير مسجلة'}. "
                f"الخطوات المسجلة: {', '.join(item.application_steps or []) or 'غير مسجلة'}. "
                f"الجهة: {item.office or 'غير مسجلة'}. "
                f"التواصل: {item.contact or 'غير مسجل'}. "
                f"ساعات العمل: {item.working_hours or 'غير مسجلة'}."
            )
            title = item.title
            source_url = item.official_source
            updated_at = item.updated_at or item.created_at
        else:
            details.append(
                f"{item.name} في {item.location_name} (الفئة: {item.category}). "
                f"الوصف: {item.description}. "
                f"أبرز المعلومات: {', '.join(item.highlights or []) or 'غير مسجلة'}. "
                f"المرافق المسجلة: {', '.join(item.facilities or []) or 'غير مسجلة'}. "
                f"أفضل وقت مسجل: {item.best_time or 'غير مسجل'}."
            )
            title = item.name
            source_url = item.official_source
            updated_at = item.updated_at or item.created_at
        sources.append({
            "title": title,
            "url": source_url,
            "updated_at": updated_at.isoformat() if updated_at else None,
        })

    context = "\n".join(details)
    return context, sources


def _rule_suggestion(description: str, selected_category: str) -> dict[str, object]:
    text = _normalize_arabic(description)
    matches = {
        category: [keyword for keyword in keywords if _normalize_arabic(keyword) in text]
        for category, keywords in CATEGORY_KEYWORDS.items()
    }
    matches = {category: terms for category, terms in matches.items() if terms}
    if matches:
        category = max(matches, key=lambda item: (len(matches[item]), item == selected_category))
    elif selected_category in REPORT_CATEGORIES:
        category = selected_category
    else:
        category = "أخرى"

    priority = "low"
    for level in ("urgent", "high", "medium"):
        if any(_normalize_arabic(term) in text for term in PRIORITY_TRIGGERS[level]):
            priority = level
            break
    category_matches = matches.get(category, [])
    confidence = min(0.94, 0.42 + 0.14 * len(category_matches) + (0.08 if selected_category == category else 0))
    if not category_matches:
        confidence = 0.42

    category_names = {
        "نظافة": "تراكم مخلفات أو قمامة",
        "إنارة": "عطل في الإنارة العامة",
        "طرق": "مشكلة في الطريق أو الرصف",
        "مياه": "مشكلة في إمداد المياه",
        "صرف صحي": "مشكلة في الصرف الصحي",
        "بيئة": "بلاغ متعلق بالبيئة",
        "خدمات عامة": "مشكلة في خدمة عامة",
        "إشغالات": "إشغال في المساحة العامة",
        "أخرى": "مشكلة تحتاج تحديدًا من الموظف المختص",
    }
    summary_detail = " ".join(description.strip().split())
    if len(summary_detail) > 220:
        summary_detail = summary_detail[:217].rstrip() + "..."
    summary = f"{category_names[category]}: {summary_detail}"
    evidence = "، ".join(category_matches[:3]) if category_matches else "الفئة التي اختارها مقدم البلاغ"
    priority_reason = {
        "low": "لم تظهر في النص مؤشرات واضحة على خطر أو تعطّل عاجل",
        "medium": "ظهرت مؤشرات على مشكلة تحتاج متابعة",
        "high": "وردت مؤشرات على خطر أو تعطل يؤثر في الاستخدام",
        "urgent": "وردت إشارة إلى خطر مباشر تستدعي تقييمًا فوريًا",
    }[priority]
    return {
        "category": category,
        "priority": priority,
        "department": DEPARTMENTS[category],
        "summary": summary,
        "reason": f"اقتراح قواعد أولي استنادًا إلى كلمات مثل «{evidence}»؛ {priority_reason}.",
        "confidence": round(confidence, 2),
        "recommended_action": _recommended_action(category, priority),
    }


def _recommended_action(category: str, priority: str) -> str:
    action = {
        "نظافة": "التحقق من الموقع وتحديد فريق النظافة المختص.",
        "إنارة": "فحص عمود الإنارة ميدانيًا وإحالته إلى فريق الكهرباء.",
        "طرق": "معاينة الطريق وتقييم الحاجة إلى تأمين الموقع أو إصلاحه.",
        "مياه": "التحقق من حالة الإمداد وإحالة البلاغ إلى جهة المياه المختصة.",
        "صرف صحي": "معاينة الموقع وإحالة البلاغ إلى فريق الصرف الصحي.",
        "بيئة": "التحقق ميدانيًا من مصدر الأثر البيئي وإحالته للجهة المختصة.",
        "خدمات عامة": "مراجعة التفاصيل وتحديد الإدارة المحلية المسؤولة.",
        "إشغالات": "التحقق من الموقع ومراجعة اختصاص الوحدة المحلية.",
        "أخرى": "مراجعة وصف البلاغ وتحديد الجهة المختصة يدويًا.",
    }[category]
    if priority == "urgent":
        return f"إحالة فورية لموظف مختص لتقييم السلامة. {action}"
    if priority == "high":
        return f"إعطاء البلاغ أولوية معاينة مرتفعة بعد مراجعة الموظف. {action}"
    return action


def suggest_report(description: str, location_name: str, selected_category: str, db=None) -> dict[str, object]:
    suggestion = _rule_suggestion(description, selected_category)
    if location_name and location_name not in suggestion["summary"]:
        suggestion["summary"] = f"{suggestion['summary']} الموقع: {location_name}."
    return suggestion


def _validate_analysis(content: str) -> dict[str, object]:
    data = json.loads(content)
    if not isinstance(data, dict):
        raise ValueError("AI response must be a JSON object")
    result = AnalysisResponse.model_validate(data)
    return result.model_dump()


async def analyze_report(description: str, selected_category: str) -> dict[str, object]:
    fallback = _rule_suggestion(description, selected_category)
    if not settings.ai_api_key:
        return {**fallback, "mode": "rules_fallback", "status": "not_configured"}

    safe_description = sanitize_for_external_ai(description)
    headers = {"Authorization": f"Bearer {settings.ai_api_key}"}
    categories = "، ".join(sorted(REPORT_CATEGORIES))
    payload = {
        "model": settings.ai_model,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "حلل وصف البلاغ فقط، دون اتخاذ قرار حكومي. أعد كائن JSON فقط بالمفاتيح "
                    "category, priority, department, summary, reason, confidence, recommended_action. "
                    f"category يجب أن تكون واحدة من: {categories}. priority واحدة من low, medium, high, urgent. "
                    f"department يجب أن تكون واحدة من: {'، '.join(sorted(set(DEPARTMENTS.values())))}. "
                    "confidence رقم بين 0 و1 يعبر عن ثقتك في هذا التصنيف، وليس قرارًا نهائيًا. "
                    "لا تخترع معلومات، ولا تذكر اسمًا أو هاتفًا أو بيانات شخصية. أجب بالعربية."
                ),
            },
            {"role": "user", "content": f"الفئة المختارة من المواطن: {selected_category}\nوصف البلاغ: {safe_description}"},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(settings.ai_api_url, json=payload, headers=headers)
            response.raise_for_status()
            content = response.json()["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("AI response content is empty or not text")
        validated = _validate_analysis(content)
        return {**validated, "mode": "ai", "status": "suggested"}
    except (httpx.HTTPError, json.JSONDecodeError, ValidationError, ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        status_name = "invalid_response" if isinstance(exc, (json.JSONDecodeError, ValidationError, ValueError, KeyError, IndexError, TypeError, AttributeError)) else "provider_error"
        logger.warning("Complaint analysis unavailable (%s); using rule-based suggestion", type(exc).__name__)
        return {**fallback, "mode": "rules_fallback", "status": status_name}


def _tokens(text: str) -> set[str]:
    normalized = _normalize_arabic(text)
    tokens = re.findall(r"[a-z0-9\u0621-\u064a]+", normalized)
    stop_words = {
        "في", "من", "على", "الى", "عن", "هذا", "هذه", "هناك", "يوجد", "وجود", "بسبب",
        "الذي", "التي", "مع", "تم", "بمنطقه", "منطقه", "شارع", "منطقة",
    }
    return {token for token in tokens if len(token) > 1 and token not in stop_words}


def text_similarity(first: str, second: str) -> float:
    first_tokens, second_tokens = _tokens(first), _tokens(second)
    if not first_tokens or not second_tokens:
        return 0.0
    jaccard = len(first_tokens & second_tokens) / len(first_tokens | second_tokens)
    sequence = SequenceMatcher(None, " ".join(sorted(first_tokens)), " ".join(sorted(second_tokens))).ratio()
    return round(0.65 * jaccard + 0.35 * sequence, 4)


async def _embedding_similarities(texts: list[str]) -> list[float] | None:
    if not settings.ai_api_key or not settings.ai_embedding_model or len(texts) < 2:
        return None
    payload = {"model": settings.ai_embedding_model, "input": [sanitize_for_external_ai(text)[:2000] for text in texts]}
    headers = {"Authorization": f"Bearer {settings.ai_api_key}"}
    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(settings.ai_embedding_api_url, json=payload, headers=headers)
            response.raise_for_status()
            embeddings = [item["embedding"] for item in response.json()["data"]]
        if len(embeddings) != len(texts) or any(not isinstance(vector, list) or not vector for vector in embeddings):
            raise ValueError("Invalid embedding response")
        target = embeddings[0]
        scores = []
        for vector in embeddings[1:]:
            if len(vector) != len(target):
                raise ValueError("Embedding dimensions do not match")
            numeric_target = [float(value) for value in target]
            numeric_vector = [float(value) for value in vector]
            if not all(math.isfinite(value) for value in numeric_target + numeric_vector):
                raise ValueError("Embedding values must be finite")
            dot = sum(left * right for left, right in zip(numeric_target, numeric_vector))
            left_norm = math.sqrt(sum(value ** 2 for value in numeric_target))
            right_norm = math.sqrt(sum(value ** 2 for value in numeric_vector))
            scores.append(max(0.0, min(1.0, dot / (left_norm * right_norm))) if left_norm and right_norm else 0.0)
        return scores
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
        logger.warning("Complaint embeddings unavailable (%s); using text overlap", type(exc).__name__)
        return None


async def find_related_reports(report, db) -> dict[str, object]:
    from datetime import datetime, timedelta, timezone
    from app.models import Report

    cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=90)
    candidates = (
        db.query(Report)
        .filter(
            Report.id != report.id,
            Report.status != "resolved",
            Report.created_at >= cutoff,
        )
        .order_by(Report.created_at.desc())
        .limit(250)
        .all()
    )

    def distance_km(candidate) -> float | None:
        if None in (report.latitude, report.longitude, candidate.latitude, candidate.longitude):
            return None
        lat1, lat2 = math.radians(report.latitude), math.radians(candidate.latitude)
        delta_lat = lat2 - lat1
        delta_lon = math.radians(candidate.longitude - report.longitude)
        value = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
        return 6371 * 2 * math.atan2(math.sqrt(value), math.sqrt(1 - value))

    candidates = [
        candidate for candidate in candidates
        if candidate.location_name == report.location_name
        or (distance_km(candidate) is not None and distance_km(candidate) <= 25)
    ]
    candidates = candidates[:40]
    if not candidates:
        return {"method": "text_fallback", "related": []}

    embedding_scores = await _embedding_similarities(
        [report.description, *(candidate.description for candidate in candidates)]
    )
    method = "embeddings" if embedding_scores is not None else "text_fallback"
    related = []
    for index, candidate in enumerate(candidates):
        text_score = embedding_scores[index] if embedding_scores is not None else text_similarity(report.description, candidate.description)
        if text_score < 0.16:
            continue
        same_category = candidate.category == report.category
        same_area = candidate.location_name == report.location_name
        proximity = distance_km(candidate)
        age_days = max(0, (report.created_at - candidate.created_at).total_seconds() / 86400)
        recency = max(0.0, 1 - age_days / 90)
        geo_score = 1.0 if same_area else (max(0.0, 1 - (proximity or 25) / 25))
        total_score = 0.65 * text_score + 0.15 * geo_score + 0.10 * float(same_category) + 0.10 * recency
        if total_score < 0.34:
            continue
        reasons = ["تشابه نصّي" if method == "text_fallback" else "تشابه دلالي بالنص"]
        reasons.append("المركز نفسه" if same_area else f"الموقع على بعد {proximity:.1f} كم")
        if same_category:
            reasons.append("الفئة متطابقة")
        reasons.append(f"أُرسل قبل {int(age_days)} يومًا وما زال مفتوحًا")
        related.append({
            "tracking_number": candidate.tracking_number,
            "score": round(total_score * 100),
            "location_name": candidate.location_name,
            "category": candidate.ai_category or candidate.category,
            "status": candidate.status,
            "is_demo": candidate.is_demo,
            "reason": "؛ ".join(reasons),
        })
    related.sort(key=lambda item: item["score"], reverse=True)
    return {"method": method, "related": related[:10]}


async def answer_question(question: str, db=None) -> dict[str, object]:
    platform_answer = retrieve_answer(question)
    database_context, sources = _approved_context(db, question) if db is not None else (None, [])
    catalog_context, catalog_sources = (
        _catalog_context(db, question) if db is not None and not database_context else (None, [])
    )
    context_parts = [value for value in (platform_answer, database_context, catalog_context) if value]
    context = "\n".join(context_parts) if context_parts else None
    if not context:
        return {
            "answer": f"{UNAVAILABLE} يمكنك السؤال باسم خدمة أو مكان مسجل في الدليل.",
            "mode": "demo",
            "status": "no_matching_information",
            "sources": [],
            "updated_at": None,
        }
    source_records = sources or catalog_sources
    updated_at = max(
        (item["updated_at"] for item in source_records if item["updated_at"]),
        default=None,
    )
    if not settings.ai_api_key:
        return {
            "answer": context,
            "mode": "demo",
            "status": "not_configured",
            "sources": source_records or [{"title": "معلومات المنصة", "url": None, "updated_at": None}],
            "updated_at": updated_at,
        }

    if catalog_context and not database_context and not platform_answer:
        return {
            "answer": catalog_context,
            "mode": "demo",
            "status": "catalog_answer",
            "sources": catalog_sources,
            "updated_at": updated_at,
        }

    headers = {"Authorization": f"Bearer {settings.ai_api_key}"}
    payload = {
        "model": settings.ai_model,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "أجب بالعربية اعتمادًا حصريًا على حقائق السياق ومصادره المعتمدة. "
                    "لا تستنتج أو تخترع إجراءات أو رسومًا أو عناوين أو أرقامًا أو متطلبات. "
                    f"إذا لم يجب السياق عن السؤال، أعد هذه العبارة حرفيًا: {UNAVAILABLE}"
                ),
            },
            {"role": "user", "content": f"السياق المعتمد: {context}\nالسؤال: {sanitize_for_external_ai(question)}"},
        ],
    }
    try:
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(settings.ai_api_url, json=payload, headers=headers)
            response.raise_for_status()
            result = response.json()
        content = result["choices"][0]["message"]["content"]
        if not isinstance(content, str):
            raise TypeError("AI response content must be text")
        answer = content.strip()
        if not answer:
            raise ValueError("AI response content is empty")
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        logger.warning("Assistant provider unavailable (%s); returning local grounded answer", type(exc).__name__)
        return {
            "answer": context,
            "mode": "fallback",
            "status": "provider_error" if isinstance(exc, httpx.HTTPError) else "invalid_response",
            "sources": source_records or [{"title": "معلومات المنصة", "url": None, "updated_at": None}],
            "updated_at": updated_at,
        }
    return {
        "answer": answer,
        "mode": "ai",
        "status": "answered",
        "sources": source_records or [{"title": "معلومات المنصة", "url": None, "updated_at": None}],
        "updated_at": updated_at,
    }

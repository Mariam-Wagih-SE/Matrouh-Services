import json
import os
import tempfile
import unittest
import asyncio
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from PIL import Image
import httpx
from sqlalchemy import create_engine, inspect, text

_test_directory = tempfile.TemporaryDirectory()
_root = Path(_test_directory.name)
os.environ["DATABASE_URL"] = f"sqlite:///{_root / 'test.db'}"
os.environ["UPLOAD_DIR"] = str(_root / "uploads")
os.environ["SECRET_KEY"] = "test-only-secret-key-not-for-use"
os.environ["ADMIN_USERNAME"] = "test-admin"
os.environ["ADMIN_PASSWORD"] = "test-password-only"

from fastapi.testclient import TestClient

from app.database import SessionLocal, engine
from app.ai_service import analyze_report, text_similarity
from app.main import app, migrate_existing_places, migrate_existing_reports, migrate_existing_services
from app.config import settings
from app.models import Place, Service
from app.seed import (
    LEGACY_SERVICE_DESCRIPTION,
    DEMO_PLACES,
    OFFICIAL_SERVICE_DETAILS,
    PREVIOUS_OFFICIAL_PLACE_DESCRIPTIONS,
    PREVIOUS_OFFICIAL_SERVICE_DESCRIPTIONS,
    PREVIOUS_OFFICIAL_SERVICE_SOURCES,
    INTERMEDIATE_OFFICIAL_PLACE_DESCRIPTIONS,
    seed_database,
)


class PlatformApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client_context = TestClient(app)
        cls.client = cls.client_context.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client_context.__exit__(None, None, None)
        engine.dispose()
        _test_directory.cleanup()

    def test_seeded_official_service_has_source_and_incomplete_entries_remain_unfilled(self):
        response = self.client.get("/api/services")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json())
        official = next(service for service in response.json() if service["title"] == "خدمات المحليات والتراخيص")
        self.assertTrue(official["is_verified"])
        self.assertFalse(official["is_demo"])
        self.assertEqual(official["official_source"], "https://lgs.gov.eg/")
        self.assertIn("متابعة الطلبات", official["description"])
        services = {service["title"]: service for service in response.json()}
        for title in (
            "الاستعلام عن خدمات الأحوال المدنية",
            "معلومات خدمات المرافق",
            "دليل الخدمات التعليمية",
            "دليل الإسعاف والطوارئ العامة",
            "معلومات النقل والمواصلات",
            "المساعدات والخدمات الاجتماعية",
        ):
            self.assertTrue(services[title]["is_verified"], title)
            self.assertFalse(services[title]["is_demo"], title)
            self.assertTrue(services[title]["description"], title)
            self.assertTrue(services[title]["official_source"].startswith("https://"), title)
        self.assertIn("121", services["معلومات خدمات المرافق"]["contact"])
        self.assertIn("19680", services["المساعدات والخدمات الاجتماعية"]["contact"])
        self.assertIn("16439", services["المساعدات والخدمات الاجتماعية"]["contact"])

    def test_service_seed_migrates_only_unchanged_default_records(self):
        title = "خدمات المحليات والتراخيص"
        with SessionLocal() as db:
            service = db.query(Service).filter(Service.title == title).one()
            fields = (
                "description", "required_documents", "application_steps", "office",
                "contact", "working_hours", "official_source", "is_verified", "is_demo",
            )
            original = {field: getattr(service, field) for field in fields}
            try:
                service.description = LEGACY_SERVICE_DESCRIPTION
                service.required_documents = []
                service.application_steps = []
                service.office = "غير متاح — يلزم التحقق من مصدر رسمي"
                service.contact = ""
                service.working_hours = ""
                service.official_source = ""
                service.is_verified = False
                service.is_demo = True
                db.commit()

                seed_database(db)
                db.refresh(service)
                self.assertEqual(service.description, OFFICIAL_SERVICE_DETAILS[title]["description"])
                self.assertTrue(service.is_verified)

                service.description = "وصف مخصص أضافه المسؤول."
                db.commit()
                seed_database(db)
                db.refresh(service)
                self.assertEqual(service.description, "وصف مخصص أضافه المسؤول.")
            finally:
                for field, value in original.items():
                    setattr(service, field, value)
                db.commit()

    def test_official_catalog_refreshes_only_unchanged_published_copy(self):
        service_title = next(iter(PREVIOUS_OFFICIAL_SERVICE_DESCRIPTIONS))
        place_name = next(iter(PREVIOUS_OFFICIAL_PLACE_DESCRIPTIONS))
        source_title = next(iter(PREVIOUS_OFFICIAL_SERVICE_SOURCES))
        with SessionLocal() as db:
            service = db.query(Service).filter(Service.title == service_title).one()
            place = db.query(Place).filter(Place.name == place_name).one()
            source_service = db.query(Service).filter(Service.title == source_title).one()
            old_service_description = service.description
            old_place_description = place.description
            old_service_source = source_service.official_source
            try:
                service.description = PREVIOUS_OFFICIAL_SERVICE_DESCRIPTIONS[service_title]
                place.description = PREVIOUS_OFFICIAL_PLACE_DESCRIPTIONS[place_name]
                source_service.official_source = PREVIOUS_OFFICIAL_SERVICE_SOURCES[source_title]
                db.commit()

                seed_database(db)
                db.refresh(service)
                db.refresh(place)
                db.refresh(source_service)
                self.assertEqual(service.description, OFFICIAL_SERVICE_DETAILS[service_title]["description"])
                expected_place = next(item for item in DEMO_PLACES if item["name"] == place_name)
                self.assertEqual(place.description, expected_place["description"])
                self.assertEqual(
                    source_service.official_source,
                    OFFICIAL_SERVICE_DETAILS[source_title]["official_source"],
                )

                place.description = INTERMEDIATE_OFFICIAL_PLACE_DESCRIPTIONS[place_name]
                source_service.official_source = PREVIOUS_OFFICIAL_SERVICE_SOURCES[source_title]
                db.commit()
                seed_database(db)
                db.refresh(place)
                db.refresh(source_service)
                self.assertEqual(place.description, expected_place["description"])
                self.assertEqual(
                    source_service.official_source,
                    OFFICIAL_SERVICE_DETAILS[source_title]["official_source"],
                )

                service.description = "وصف خاص أضافه المسؤول."
                place.description = "وصف خاص بالمكان أضافه المسؤول."
                source_service.official_source = "https://example.org/custom-source"
                db.commit()
                seed_database(db)
                db.refresh(service)
                db.refresh(place)
                db.refresh(source_service)
                self.assertEqual(service.description, "وصف خاص أضافه المسؤول.")
                self.assertEqual(place.description, "وصف خاص بالمكان أضافه المسؤول.")
                self.assertEqual(source_service.official_source, "https://example.org/custom-source")
            finally:
                service.description = old_service_description
                place.description = old_place_description
                source_service.official_source = old_service_source
                db.commit()

    def test_public_place_catalog_is_searchable_and_labeled(self):
        response = self.client.get("/api/places")
        self.assertEqual(response.status_code, 200)
        places = response.json()
        self.assertGreaterEqual(len(places), 5)
        official_names = {
            "عين كليوباترا", "شاطئ كليوباترا", "واحة سيوة",
            "العلمين الجديدة والساحل الشمالي", "بئر واحد", "البحيرات الملحية في سيوة",
            "بحر الرمال الأعظم", "المية البيضاء", "ممشى العلمين الجديدة", "متحف العلمين",
            "أنشطة مائية في مرسى مطروح",
        }
        official = [place for place in places if place["name"] in official_names]
        self.assertEqual({place["name"] for place in official}, official_names)
        self.assertTrue(all(
            place["is_verified"] and not place["is_demo"] and place["official_source"].startswith("https://")
            for place in official
        ))
        self.assertTrue(all(place["description"] and place["highlights"] for place in official))
        self.assertTrue(all(
            place["is_demo"] and not place["is_verified"]
            for place in places if place["name"] not in official_names
        ))
        filtered = self.client.get("/api/places?category=واحات&location=سيوة")
        self.assertEqual(filtered.status_code, 200)
        self.assertTrue(any(
            place["name"] in {"واحة سيوة", "عين كليوباترا", "جبل الدكرور"}
            for place in filtered.json()
        ))

    def test_admin_place_verification_requires_a_valid_official_source(self):
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        payload = {
            "name": "مكان تجريبي للإدارة",
            "category": "مدن ومعالم",
            "location_name": "مرسى مطروح",
            "description": "وصف تجريبي لا يمثل جهة رسمية حتى يتم التحقق.",
            "highlights": ["ميزة تجريبية"],
            "facilities": ["مرفق تجريبي"],
            "best_time": "يلزم التأكيد",
            "official_source": "",
            "is_verified": False,
            "is_demo": True,
            "latitude": None,
            "longitude": None,
        }
        payload["is_verified"] = True
        rejected = self.client.post("/api/admin/places", json=payload, headers=headers)
        self.assertEqual(rejected.status_code, 422)
        payload["official_source"] = "javascript:alert(1)"
        rejected = self.client.post("/api/admin/places", json=payload, headers=headers)
        self.assertEqual(rejected.status_code, 422)
        payload["official_source"] = ""
        payload["is_verified"] = False
        payload["is_demo"] = True
        response = self.client.post("/api/admin/places", json=payload, headers=headers)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["is_demo"])

    def test_admin_service_details_are_saved_and_verified_entries_need_a_source(self):
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        payload = {
            "title": "خدمة اختبار التفاصيل",
            "category": "خدمات مدنية",
            "description": "تفاصيل تجريبية للاختبار وليست معلومات حكومية.",
            "required_documents": ["مستند تجريبي"],
            "application_steps": ["خطوة تجريبية"],
            "office": "جهة اختبار",
            "contact": "contact@example.invalid",
            "working_hours": "ساعات تجريبية",
            "official_source": "",
            "is_verified": True,
            "is_demo": False,
        }
        response = self.client.post("/api/admin/services", json=payload, headers=headers)
        self.assertEqual(response.status_code, 422)

        payload["official_source"] = "javascript:alert(1)"
        response = self.client.post("/api/admin/services", json=payload, headers=headers)
        self.assertEqual(response.status_code, 422)

        payload["official_source"] = "https://example.org/test-source"
        payload["is_verified"] = False
        payload["is_demo"] = True
        response = self.client.post("/api/admin/services", json=payload, headers=headers)
        self.assertEqual(response.status_code, 201)
        service = response.json()
        self.assertEqual(service["required_documents"], ["مستند تجريبي"])
        self.assertEqual(service["application_steps"], ["خطوة تجريبية"])
        self.assertEqual(service["official_source"], "https://example.org/test-source")

        public_entry = next(
            item for item in self.client.get("/api/services").json()
            if item["id"] == service["id"]
        )
        self.assertEqual(public_entry["contact"], "contact@example.invalid")
        self.assertEqual(public_entry["working_hours"], "ساعات تجريبية")

    def test_startup_sample_report_is_identified_as_fictional(self):
        response = self.client.get("/api/reports/MTR-DEMO-001")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_demo"])
        self.assertEqual(response.json()["status"], "under_review")
        self.assertIn("تجريبي للعرض", response.json()["history"][0]["note"])

    def test_arabic_dashboard_markup_and_responsive_rtl_styles_are_present(self):
        project = Path(__file__).resolve().parents[1]
        html = (project / "static" / "index.html").read_text(encoding="utf-8")
        css = (project / "static" / "styles.css").read_text(encoding="utf-8")
        self.assertIn('<html lang="ar" dir="rtl">', html)
        self.assertIn('id="adminCategory"', html)
        self.assertIn('id="mapCategory"', html)
        self.assertIn('html[dir="ltr"] body', css)
        self.assertIn("@media (max-width: 640px)", css)
        self.assertIn(".admin-date-filters", css)

    def test_report_submission_tracking_and_status_history(self):
        payload = {
            "location_name": "مرسى مطروح",
            "category": "إنارة",
            "description": "عمود إنارة لا يعمل في الشارع.",
        }
        response = self.client.post("/api/reports", data={"payload": json.dumps(payload, ensure_ascii=False)})
        self.assertEqual(response.status_code, 201)
        tracking_number = response.json()["tracking_number"]
        self.assertTrue(tracking_number.startswith("MTR-"))
        self.assertNotIn("description", response.json())

        tracking = self.client.get(f"/api/reports/{tracking_number}")
        self.assertEqual(tracking.status_code, 200)
        self.assertEqual(tracking.json()["status"], "new")
        self.assertEqual(len(tracking.json()["history"]), 1)

    def test_report_receives_reviewable_ai_suggestions(self):
        payload = {
            "location_name": "مرسى مطروح",
            "category": "أخرى",
            "description": "توجد حفرة خطيرة في الطريق تسبب خطرًا للحركة.",
        }
        response = self.client.post("/api/reports", data={"payload": json.dumps(payload, ensure_ascii=False)})
        self.assertEqual(response.status_code, 201)
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        tracking = response.json()["tracking_number"]
        detail = self.client.get("/api/admin/reports", headers=headers)
        report = next(item for item in detail.json() if item["tracking_number"] == tracking)
        self.assertEqual(report["ai_category"], "طرق")
        self.assertIn("خطير", report["ai_summary"] + " ")
        self.assertEqual(report["ai_priority"], "high")
        self.assertEqual(report["ai_department"], "قسم الطرق والرصف")
        self.assertEqual(report["category"], "أخرى")
        self.assertFalse(report["ai_approved"])
        self.assertEqual(report["ai_mode"], "rules_fallback")
        self.assertEqual(report["ai_status"], "not_configured")
        self.assertTrue(report["ai_reason"])
        self.assertGreater(report["ai_confidence"], 0)

    def test_rule_analysis_handles_arabic_matrouh_examples(self):
        examples = [
            (
                "عطل في عمود إنارة في شارع بمدينة سيوة مما يجعل الطريق مظلمًا وخطيرًا ليلًا.",
                "إنارة", "high", "قسم الإنارة والكهرباء",
            ),
            (
                "تراكم قمامة في منطقة سكنية بمرسى مطروح.",
                "نظافة", "medium", "وحدة النظافة المحلية",
            ),
            (
                "وجود حفرة كبيرة وخطيرة في طريق بمنطقة الحمام.",
                "طرق", "high", "قسم الطرق والرصف",
            ),
            (
                "ضعف أو انقطاع المياه في منطقة الضبعة منذ الصباح.",
                "مياه", "high", "قطاع المياه",
            ),
        ]
        with patch.object(settings, "ai_api_key", ""):
            for description, category, priority, department in examples:
                with self.subTest(description=description):
                    suggestion = asyncio.run(analyze_report(description, "أخرى"))
                    self.assertEqual(suggestion["category"], category)
                    self.assertEqual(suggestion["priority"], priority)
                    self.assertEqual(suggestion["department"], department)
                    self.assertTrue(suggestion["summary"])
                    self.assertTrue(suggestion["reason"])

    def test_invalid_ai_response_falls_back_to_labeled_rules(self):
        class MockClient:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

            async def post(self, *_args, **_kwargs):
                return httpx.Response(
                    200,
                    json={"choices": [{"message": {"content": '{"category":"unknown"}'}}]},
                    request=httpx.Request("POST", "https://ai.example.test/chat/completions"),
                )

        with patch.object(settings, "ai_api_key", "test-key"), \
             patch("app.ai_service.httpx.AsyncClient", MockClient):
            suggestion = asyncio.run(analyze_report("حفرة كبيرة وخطيرة في الطريق", "أخرى"))
        self.assertEqual(suggestion["mode"], "rules_fallback")
        self.assertEqual(suggestion["status"], "invalid_response")
        self.assertEqual(suggestion["category"], "طرق")

    def test_ai_timeout_falls_back_and_does_not_send_separate_personal_fields(self):
        sent = {}

        class MockClient:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

            async def post(self, _url, json, **_kwargs):
                sent.update(json)
                raise httpx.TimeoutException("mock timeout")

        complaint = "انقطاع المياه؛ اسمي أحمد علي، للتواصل 01012345678 أو test.person@example.com"
        with patch.object(settings, "ai_api_key", "test-key"), \
             patch("app.ai_service.httpx.AsyncClient", MockClient):
            suggestion = asyncio.run(analyze_report(complaint, "مياه"))
        request_text = sent["messages"][1]["content"]
        self.assertNotIn("01012345678", request_text)
        self.assertNotIn("test.person@example.com", request_text)
        self.assertNotIn("أحمد علي", request_text)
        self.assertEqual(suggestion["mode"], "rules_fallback")
        self.assertEqual(suggestion["status"], "provider_error")

    def test_valid_ai_response_is_used_after_schema_validation(self):
        sent = {}

        class MockClient:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

            async def post(self, _url, **kwargs):
                sent.update(kwargs["json"])
                content = json.dumps({
                    "category": "مياه",
                    "priority": "high",
                    "department": "قطاع المياه",
                    "summary": "انقطاع المياه عن المنطقة.",
                    "reason": "الوصف يشير إلى انقطاع إمداد المياه.",
                    "confidence": 0.87,
                    "recommended_action": "التحقق من الإمداد وإحالة البلاغ للجهة المختصة.",
                }, ensure_ascii=False)
                return httpx.Response(
                    200,
                    json={"choices": [{"message": {"content": content}}]},
                    request=httpx.Request("POST", "https://ai.example.test/chat/completions"),
                )

        with patch.object(settings, "ai_api_key", "test-key"), \
             patch("app.ai_service.httpx.AsyncClient", MockClient):
            suggestion = asyncio.run(analyze_report("انقطاع المياه في الضبعة", "مياه"))
        self.assertEqual(suggestion["mode"], "ai")
        self.assertEqual(suggestion["status"], "suggested")
        self.assertEqual(suggestion["confidence"], 0.87)
        self.assertIn("مياه", sent["messages"][0]["content"])

    def test_arabic_text_similarity_distinguishes_related_descriptions(self):
        self.assertGreater(
            text_similarity("حفرة عميقة وخطيرة في طريق الحمام", "حفرة كبيرة في الطريق بمنطقة الحمام"),
            0.25,
        )
        self.assertLess(
            text_similarity("حفرة عميقة وخطيرة في طريق الحمام", "عمود إنارة جديد يعمل بصورة جيدة"),
            0.25,
        )

    def test_admin_can_record_a_review_decision_and_view_audit_trail(self):
        report = self.client.post(
            "/api/reports",
            data={"payload": json.dumps({
                "location_name": "الحمام",
                "category": "أخرى",
                "description": "حفرة كبيرة وخطيرة في الطريق بمنطقة الحمام.",
            }, ensure_ascii=False)},
        ).json()
        path = f"/api/admin/reports/{report['tracking_number']}/analysis"
        self.assertEqual(self.client.patch(path, json={"decision": "accepted"}).status_code, 401)
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        reviewed = self.client.patch(path, json={"decision": "accepted", "note": "تمت المعاينة"}, headers=headers)
        self.assertEqual(reviewed.status_code, 200)
        self.assertEqual(reviewed.json()["category"], "طرق")
        self.assertEqual(reviewed.json()["priority"], "high")
        self.assertTrue(reviewed.json()["ai_approved"])
        self.assertEqual(reviewed.json()["ai_review_decision"], "accepted")
        self.assertEqual(reviewed.json()["ai_reviews"][0]["changed_by"], "test-admin")
        self.assertEqual(reviewed.json()["ai_reviews"][0]["note"], "تمت المعاينة")
        manual = self.client.patch(path, json={
            "decision": "manual",
            "category": "صرف صحي",
            "priority": "medium",
            "department": "قطاع الصرف الصحي",
        }, headers=headers)
        self.assertEqual(manual.status_code, 200)
        self.assertEqual(manual.json()["category"], "صرف صحي")
        self.assertEqual(manual.json()["ai_reviews"][-1]["decision"], "manual")

    def test_assistant_uses_verified_database_entries_and_returns_source_metadata(self):
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        verified = {
            "title": "خدمة مياه موثقة للاختبار",
            "category": "مرافق",
            "description": "بيانات إرشادية عن خدمات المياه للاختبار.",
            "required_documents": ["مستند منشور"],
            "application_steps": ["خطوة منشورة"],
            "office": "",
            "contact": "",
            "working_hours": "",
            "official_source": "https://example.org/water",
            "is_verified": True,
            "is_demo": False,
        }
        response = self.client.post("/api/admin/services", json=verified, headers=headers)
        self.assertEqual(response.status_code, 201)
        unverified = {**verified, "title": "سجل غير موثق", "is_verified": False, "is_demo": True}
        self.assertEqual(self.client.post("/api/admin/services", json=unverified, headers=headers).status_code, 201)
        with patch.object(settings, "ai_api_key", ""):
            answer = self.client.post("/api/chat", json={"question": "مياه خدمة مياه موثقة للاختبار"})
        self.assertEqual(answer.status_code, 200)
        self.assertIn("خدمة مياه موثقة للاختبار", answer.json()["answer"])
        self.assertNotIn("سجل غير موثق", answer.json()["answer"])
        self.assertEqual(answer.json()["sources"][0]["url"], "https://example.org/water")
        self.assertTrue(answer.json()["sources"][0]["updated_at"])
        unavailable = self.client.post("/api/chat", json={"question": "ما رقم هاتف عيادة بالضبعة؟"})
        self.assertIn("لا تتوفر", unavailable.json()["answer"])
        with SessionLocal() as db:
            db.execute(text("DELETE FROM services WHERE title IN ('خدمة مياه موثقة للاختبار', 'سجل غير موثق')"))
            db.commit()

    def test_related_complaints_require_text_similarity_not_only_area_and_category(self):
        def submit(description):
            return self.client.post(
                "/api/reports",
                data={"payload": json.dumps({
                    "location_name": "الحمام",
                    "category": "طرق",
                    "description": description,
                }, ensure_ascii=False)},
            ).json()["tracking_number"]

        target = submit("حفرة عميقة وخطيرة في طريق الحمام بجوار المدرسة.")
        unrelated = submit("عمود إنارة جديد يعمل بصورة جيدة ولا توجد أعطال.")
        similar = submit("ظهرت حفرة كبيرة وخطيرة في الطريق بجوار المدرسة بمنطقة الحمام.")
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        self.assertEqual(self.client.get(f"/api/admin/reports/{target}/related").status_code, 401)
        response = self.client.get(f"/api/admin/reports/{target}/related", headers=headers)
        self.assertEqual(response.status_code, 200)
        related_numbers = [item["tracking_number"] for item in response.json()["related"]]
        self.assertIn(similar, related_numbers)
        self.assertNotIn(unrelated, related_numbers)
        self.assertEqual(response.json()["method"], "text_fallback")

    def test_related_complaints_use_embeddings_when_configured(self):
        first = self.client.post(
            "/api/reports",
            data={"payload": json.dumps({
                "location_name": "سيوة",
                "category": "طرق",
                "description": "حفرة عميقة قرب الطريق في سيوة.",
            }, ensure_ascii=False)},
        ).json()["tracking_number"]
        self.client.post(
            "/api/reports",
            data={"payload": json.dumps({
                "location_name": "سيوة",
                "category": "طرق",
                "description": "حفرة في الطريق تحتاج إلى معاينة.",
            }, ensure_ascii=False)},
        )
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        class MockClient:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

            async def post(self, _url, **kwargs):
                vectors = [
                    [1.0, 0.0] if "حفرة" in value else [0.0, 1.0]
                    for value in kwargs["json"]["input"]
                ]
                return httpx.Response(
                    200,
                    json={"data": [{"embedding": vector} for vector in vectors]},
                    request=httpx.Request("POST", "https://ai.example.test/embeddings"),
                )

        with patch.object(settings, "ai_api_key", "test-key"), \
             patch.object(settings, "ai_embedding_model", "test-embedding"), \
             patch("app.ai_service.httpx.AsyncClient", MockClient):
            response = self.client.get(f"/api/admin/reports/{first}/related", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["method"], "embeddings")
        self.assertTrue(response.json()["related"])

    def test_dashboard_date_filter_returns_only_matching_records(self):
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        response = self.client.get(f"/api/admin/overview?date_from={tomorrow}&date_to={tomorrow}", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["reports"]["total"], 0)
        invalid = self.client.get(
            f"/api/admin/reports?date_from={tomorrow}&date_to=2020-01-01",
            headers=headers,
        )
        self.assertEqual(invalid.status_code, 422)

    def test_report_image_must_be_a_valid_supported_image(self):
        payload = {
            "location_name": "سيوة",
            "category": "نظافة",
            "description": "مخلفات في الطريق تحتاج متابعة.",
        }
        response = self.client.post(
            "/api/reports",
            data={"payload": json.dumps(payload, ensure_ascii=False)},
            files={"image": ("fake.jpg", b"not an image", "image/jpeg")},
        )
        self.assertEqual(response.status_code, 415)

    def test_valid_report_image_is_saved_and_oversized_upload_is_rejected(self):
        payload = {
            "location_name": "سيوة",
            "category": "نظافة",
            "description": "مخلفات في الطريق تحتاج متابعة.",
        }
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color=(21, 158, 170)).save(image_buffer, format="PNG")
        response = self.client.post(
            "/api/reports",
            data={"payload": json.dumps(payload, ensure_ascii=False)},
            files={"image": ("test.png", image_buffer.getvalue(), "image/png")},
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(list((_root / "uploads").glob("*.png"))), 1)
        tracking_number = response.json()["tracking_number"]
        image_route = f"/api/admin/reports/{tracking_number}/image"
        self.assertEqual(self.client.get(image_route).status_code, 401)

        oversized = b"\0" * (5 * 1024 * 1024 + 1)
        rejected = self.client.post(
            "/api/reports",
            data={"payload": json.dumps(payload, ensure_ascii=False)},
            files={"image": ("large.png", oversized, "image/png")},
        )
        self.assertEqual(rejected.status_code, 413)

        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        admin_reports = self.client.get(
            f"/api/admin/reports?search={tracking_number}",
            headers=headers,
        )
        report = next(item for item in admin_reports.json() if item["tracking_number"] == tracking_number)
        public_file = self.client.get(f"/uploads/{report['image_path']}")
        self.assertEqual(public_file.status_code, 404)

        authorized_image = self.client.get(image_route, headers=headers)
        self.assertEqual(authorized_image.status_code, 200)
        self.assertEqual(authorized_image.headers["content-type"], "image/png")
        self.assertEqual(authorized_image.headers["cache-control"], "private, no-store")
    def test_admin_authentication_and_status_update(self):
        payload = {
            "citizen_name": "اسم خاص للاختبار",
            "phone": "+201000000001",
            "location_name": "العلمين",
            "category": "طرق",
            "description": "تجربة وصف خاص لا يجب أن يظهر في ملف التصدير.",
        }
        report = self.client.post("/api/reports", data={"payload": json.dumps(payload, ensure_ascii=False)}).json()
        self.assertEqual(self.client.get("/api/admin/reports").status_code, 401)

        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        self.assertEqual(login.status_code, 200)
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        update = self.client.patch(
            f"/api/admin/reports/{report['tracking_number']}/status",
            json={
                "status": "in_progress",
                "note": "بدأت متابعة البلاغ",
                "priority": "urgent",
                "assigned_department": "فريق متابعة تجريبي",
                "internal_note": "ملاحظة متابعة داخلية للاختبار",
            },
            headers=headers,
        )
        self.assertEqual(update.status_code, 200)
        self.assertEqual(update.json()["priority"], "urgent")
        self.assertEqual(update.json()["internal_notes"][0]["note"], "ملاحظة متابعة داخلية للاختبار")
        unchanged_department = self.client.patch(
            f"/api/admin/reports/{report['tracking_number']}/status",
            json={"status": "in_progress"},
            headers=headers,
        )
        self.assertEqual(unchanged_department.json()["assigned_department"], "فريق متابعة تجريبي")

        tracking = self.client.get(f"/api/reports/{report['tracking_number']}")
        self.assertEqual(tracking.json()["status"], "in_progress")
        self.assertEqual(len(tracking.json()["history"]), 2)
        self.assertNotIn("internal_note", tracking.json())
        self.assertNotIn("internal_notes", tracking.json())
        self.assertEqual(tracking.json()["history"][-1]["note"], "بدأت متابعة البلاغ")
        priority_filter = self.client.get("/api/admin/reports?priority=urgent", headers=headers)
        self.assertEqual(priority_filter.status_code, 200)
        self.assertEqual(
            [item["tracking_number"] for item in priority_filter.json()],
            [report["tracking_number"]],
        )

        export = self.client.get(
            "/api/admin/reports/export.csv",
            headers=headers,
        )
        self.assertEqual(export.status_code, 200)
        self.assertIn("MTR-", export.text)
        self.assertNotIn("اسم خاص للاختبار", export.text)
        self.assertNotIn("+201000000001", export.text)
        self.assertNotIn("وصف خاص لا يجب أن يظهر", export.text)

    def test_community_insights_only_return_aggregated_report_data(self):
        payload = {
            "citizen_name": "معلومات شخصية لا يجب أن تظهر",
            "phone": "+201000000002",
            "location_name": "سيوة",
            "category": "نظافة",
            "description": "وصف بلاغ يظل خاصًا ولا يظهر في المؤشرات.",
        }
        self.client.post("/api/reports", data={"payload": json.dumps(payload, ensure_ascii=False)})
        response = self.client.get("/api/community/insights")

        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.json()["total"], 1)
        self.assertTrue(any(item["name"] == "سيوة" and item["count"] >= 1 for item in response.json()["by_location"]))
        self.assertNotIn("phone", response.text)
        self.assertNotIn("tracking_number", response.text)
        self.assertNotIn("وصف بلاغ يظل خاصًا", response.text)

    def test_admin_overview_includes_monthly_repeated_and_map_data(self):
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        response = self.client.get("/api/admin/overview", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertIn("monthly_trends", response.json())
        self.assertIn("repeated_areas", response.json())
        self.assertIn("map_points", response.json())

    def test_existing_report_tables_receive_operations_columns(self):
        legacy_engine = create_engine(f"sqlite:///{_root / 'legacy.db'}")
        with legacy_engine.begin() as connection:
            connection.execute(text(
                "CREATE TABLE reports (id INTEGER PRIMARY KEY, tracking_number VARCHAR(24) NOT NULL)"
            ))
            connection.execute(text("INSERT INTO reports (id, tracking_number) VALUES (1, 'MTR-LEGACY')"))
            connection.execute(text(
                "CREATE TABLE services (id INTEGER PRIMARY KEY, title VARCHAR(180) NOT NULL)"
            ))
            connection.execute(text("CREATE TABLE places (id INTEGER PRIMARY KEY, name VARCHAR(180) NOT NULL)"))

        with patch("app.main.engine", legacy_engine):
            migrate_existing_reports()
            migrate_existing_services()
            migrate_existing_places()

        columns = {column["name"] for column in inspect(legacy_engine).get_columns("reports")}
        self.assertTrue({
            "priority", "assigned_department", "internal_note", "ai_reason",
            "ai_confidence", "ai_recommended_action", "ai_mode", "ai_status",
            "ai_review_decision",
        }.issubset(columns))
        service_columns = {column["name"] for column in inspect(legacy_engine).get_columns("services")}
        self.assertTrue({"official_source", "updated_at"}.issubset(service_columns))
        place_columns = {column["name"] for column in inspect(legacy_engine).get_columns("places")}
        self.assertTrue({"created_at", "updated_at"}.issubset(place_columns))
        with legacy_engine.connect() as connection:
            priority = connection.execute(
                text("SELECT priority FROM reports WHERE tracking_number = 'MTR-LEGACY'")
            ).scalar_one()
        self.assertEqual(priority, "normal")
        legacy_engine.dispose()

    def test_assistant_does_not_invent_official_procedures(self):
        response = self.client.post("/api/chat", json={"question": "هل تقدمون منحة دراسية للاجئين؟"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "demo")
        self.assertIn("لا تتوفر", response.json()["answer"])
        known_answer = self.client.post("/api/chat", json={"question": "كيف أتابع بلاغي؟"})
        self.assertEqual(known_answer.status_code, 200)
        self.assertEqual(known_answer.json()["mode"], "demo")
        self.assertIn("رقم التتبع", known_answer.json()["answer"])

    def test_assistant_answers_from_official_catalog_entries(self):
        with patch.object(settings, "ai_api_key", ""):
            services = self.client.post("/api/chat", json={"question": "ايه الخدمات المتاحة في المنصة؟"})
            place = self.client.post("/api/chat", json={"question": "إيه تفاصيل عين كليوباترا في سيوة؟"})

        self.assertEqual(services.status_code, 200)
        self.assertIn("خدمات المحليات والتراخيص", services.json()["answer"])
        self.assertEqual(services.json()["status"], "not_configured")
        self.assertTrue(any(item["url"] == "https://lgs.gov.eg/" for item in services.json()["sources"]))
        self.assertIn("بوابة السياحة الرسمية", place.json()["answer"])
        self.assertIn("عين كليوباترا", place.json()["answer"])
        self.assertEqual(place.json()["status"], "not_configured")
        self.assertTrue(any(
            item["url"] == "https://www.experienceegypt.eg/en/city/15/siwa-oasis"
            for item in place.json()["sources"]
        ))

    def test_assistant_falls_back_to_local_answer_when_ai_provider_fails(self):
        class MockClient:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

            async def post(self, *_args, **_kwargs):
                raise httpx.TimeoutException("mock timeout")

        with patch.object(settings, "ai_api_key", "test-key"), \
             patch("app.ai_service.httpx.AsyncClient", MockClient):
            response = self.client.post("/api/chat", json={"question": "كيف أتابع بلاغي؟"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "fallback")
        self.assertEqual(response.json()["status"], "provider_error")
        self.assertIn("رقم التتبع", response.json()["answer"])

    def test_assistant_uses_configured_ai_for_approved_information(self):
        login = self.client.post(
            "/api/admin/login",
            json={"username": "test-admin", "password": "test-password-only"},
        )
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        service = {
            "title": "إرشادات اختبار ترخيص مياه موثق",
            "category": "مرافق",
            "description": "سجل توثيقي للاختبار فقط.",
            "required_documents": ["مستند منشور للاختبار"],
            "application_steps": ["خطوة منشورة للاختبار"],
            "office": "جهة اختبار",
            "contact": "",
            "working_hours": "",
            "official_source": "https://example.org/verified-service",
            "is_verified": True,
            "is_demo": False,
        }
        created = self.client.post("/api/admin/services", json=service, headers=headers)
        self.assertEqual(created.status_code, 201)
        sent = {}

        class MockClient:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

            async def post(self, _url, **kwargs):
                sent.update(kwargs["json"])
                return httpx.Response(
                    200,
                    json={"choices": [{"message": {"content": "المستند المسجل هو مستند منشور للاختبار."}}]},
                    request=httpx.Request("POST", "https://ai.example.test/chat/completions"),
                )

        with patch.object(settings, "ai_api_key", "test-key"), \
             patch("app.ai_service.httpx.AsyncClient", MockClient):
            response = self.client.post(
                "/api/chat",
                json={"question": "ما مستندات إرشادات اختبار ترخيص مياه موثق؟"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "ai")
        self.assertIn("مستند منشور للاختبار", sent["messages"][1]["content"])
        self.assertEqual(response.json()["sources"][0]["url"], service["official_source"])
        with SessionLocal() as db:
            db.execute(text("DELETE FROM services WHERE title = :title"), {"title": service["title"]})
            db.commit()

    def test_assistant_invalid_ai_response_falls_back_to_local_answer(self):
        class MockClient:
            def __init__(self, **_kwargs):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *_args):
                return None

            async def post(self, *_args, **_kwargs):
                return httpx.Response(
                    200,
                    json={},
                    request=httpx.Request("POST", "https://ai.example.test/chat/completions"),
                )

        with patch.object(settings, "ai_api_key", "test-key"), \
             patch("app.ai_service.httpx.AsyncClient", MockClient):
            response = self.client.post("/api/chat", json={"question": "كيف أتابع بلاغي؟"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["mode"], "fallback")
        self.assertEqual(response.json()["status"], "invalid_response")
        self.assertIn("رقم التتبع", response.json()["answer"])


if __name__ == "__main__":
    unittest.main()

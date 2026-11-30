from datetime import datetime, time
import shutil
import tempfile
from unittest.mock import MagicMock, patch

import requests
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from core.models import CallbackTicket, Correction, Query, Reminder
from core.services import intent, knowledge, reminders


class IntentClassificationTests(TestCase):
    def test_tamil_disease_classification(self):
        res = intent.classify("தக்காளி இலையில் மஞ்சள் புள்ளி இருக்கு")
        self.assertEqual(res["intent"], "disease")
        self.assertEqual(res["source"], "keywords")

    def test_code_mixed_price_classification(self):
        self.assertEqual(intent.classify("Coimbatore tomato rate")["intent"], "price")
        self.assertEqual(intent.classify("नाशिक कांदा भाव")["intent"], "price")
        self.assertEqual(intent.classify("patna dhan mandi bhav")["intent"], "price")

    def test_weather_classification(self):
        self.assertEqual(intent.classify("Coimbatore mazhai varuma")["intent"], "weather")
        self.assertEqual(intent.classify("patna barish weather")["intent"], "weather")

    def test_reminder_classification(self):
        res = intent.classify("Naalaikku kaalaila sayaan spray-a gnabagapaduthunga")
        self.assertEqual(res["intent"], "reminder")

    def test_unclear_never_guesses(self):
        self.assertEqual(intent.classify("vanakkam nalla irukkingala")["intent"], "unclear")
        # Tie between price and weather -> must return unclear
        self.assertEqual(intent.classify("mandi weather")["intent"], "unclear")


class ReminderParsingTests(TestCase):
    def test_tamil_reminder_tomorrow_morning(self):
        now = timezone.make_aware(datetime(2026, 11, 30, 10, 0), timezone.get_current_timezone())
        parsed = reminders.parse_reminder("Naalaikku kaalaila sayaan spray-a gnabagapaduthunga", now=now)
        local_due = timezone.localtime(parsed["due_at"])
        self.assertEqual(local_due.date(), datetime(2026, 12, 1).date())
        self.assertEqual(local_due.time(), time(7, 0))
        self.assertIn("sayaan", parsed["task"])
        self.assertIn("spray", parsed["task"])

    def test_hindi_reminder_explicit_evening_time(self):
        now = timezone.make_aware(datetime(2026, 11, 30, 10, 0), timezone.get_current_timezone())
        parsed = reminders.parse_reminder("kal shaam 5 baje khaad dalna yaad dilana", now=now)
        local_due = timezone.localtime(parsed["due_at"])
        self.assertEqual(local_due.date(), datetime(2026, 12, 1).date())
        self.assertEqual(local_due.time(), time(17, 0))
        self.assertIn("khaad", parsed["task"])


class QueryAndApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self._tmp_media = tempfile.mkdtemp()
        self._media_override = override_settings(MEDIA_ROOT=self._tmp_media)
        self._media_override.enable()

    def tearDown(self):
        self._media_override.disable()
        shutil.rmtree(self._tmp_media, ignore_errors=True)

    def test_health_endpoint_hides_secrets(self):
        resp = self.client.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["status"], "ok")
        self.assertNotIn("SARVAM_API_KEY", body)
        self.assertNotIn("SECRET_KEY", body)

    def test_tamil_tomato_yellow_spots_disease_answer(self):
        resp = self.client.post(
            "/api/query",
            {
                "transcript": "தக்காளி இலையில் மஞ்சள் புள்ளி இருக்கு",
                "confidence": 0.92,
                "language": "ta",
                "device_id": "farmer-1",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data["intent"], "disease")
        self.assertEqual(data["data"]["disease_id"], "tomato_early_blight")
        self.assertTrue(data["answer"].endswith("?"))
        # Must include label & officer warning and never give a pesticide dose
        self.assertIn("வேளாண் அலுவலரைக்", data["answer"])
        self.assertNotRegex(data["answer"].lower(), r"\b\d+\s*(ml|g|gm|kg|l)\b")
        self.assertGreaterEqual(len(knowledge.load_diseases()), 10)

    def test_mandi_prices_returns_three_demo_mandis(self):
        resp = self.client.post(
            "/api/query",
            {"transcript": "Coimbatore tomato vilai enna", "confidence": 0.9, "language": "ta"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["intent"], "price")
        self.assertTrue(body["demo"])
        self.assertEqual(len(body["data"]["mandis"]), 3)

        api_resp = self.client.get("/api/mandi-prices?crop=tomato&district=Coimbatore")
        self.assertEqual(api_resp.status_code, 200)
        self.assertTrue(api_resp.json()["demo"])
        self.assertEqual(len(api_resp.json()["mandis"]), 3)

    @override_settings(MANDI_API_KEY="bad-key", WEATHER_API_KEY="bad-key")
    @patch("requests.get", side_effect=requests.Timeout("network down"))
    def test_live_api_failure_falls_back_to_demo_data(self, _mock_get):
        mandi_resp = self.client.get("/api/mandi-prices?crop=onion&district=Nashik")
        self.assertEqual(mandi_resp.status_code, 200)
        self.assertTrue(mandi_resp.json()["demo"])
        self.assertTrue(mandi_resp.json()["live_error"])
        self.assertEqual(len(mandi_resp.json()["mandis"]), 3)

        weather_resp = self.client.get("/api/weather?district=Patna")
        self.assertEqual(weather_resp.status_code, 200)
        self.assertTrue(weather_resp.json()["demo"])
        self.assertTrue(weather_resp.json()["live_error"])
        self.assertEqual(len(weather_resp.json()["days"]), 2)

    def test_reminder_save_list_and_delete(self):
        resp = self.client.post(
            "/api/query",
            {
                "transcript": "Naalaikku kaalaila sayaan spray-a gnabagapaduthunga",
                "confidence": 0.95,
                "language": "ta",
                "device_id": "farmer-rem",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        rem = resp.json()["reminder"]
        self.assertIsNotNone(rem)
        self.assertTrue(resp.json()["offer_reminder_callback"])

        list_resp = self.client.get("/api/reminders?device_id=farmer-rem")
        self.assertEqual(list_resp.status_code, 200)
        self.assertEqual(len(list_resp.json()["reminders"]), 1)

        del_resp = self.client.delete(f"/api/reminders/{rem['id']}")
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(Reminder.objects.count(), 0)

    def test_low_confidence_readback_and_callback_after_two_attempts(self):
        resp = self.client.post(
            "/api/query",
            {
                "transcript": "Naalaikku kaalaila spray gnabagapaduthunga",
                "confidence": 0.4,
                "language": "ta",
                "attempt": 1,
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["status"], "needs_confirmation")
        self.assertTrue(body["needs_confirmation"])
        self.assertIn("நீங்க இது தான் கேட்டீங்களா?", body["answer"])
        # Must not create a reminder before confirmation
        self.assertEqual(Reminder.objects.count(), 0)

        resp2 = self.client.post(
            "/api/query",
            {"transcript": "unclear mumble", "confidence": 0.35, "language": "ta", "attempt": 2},
            format="json",
        )
        self.assertEqual(resp2.status_code, 200)
        self.assertTrue(resp2.json()["offer_callback"])

        cb_resp = self.client.post(
            "/api/callback",
            {"phone_number": "9876543210", "language": "ta", "reason": "unclear"},
            format="json",
        )
        self.assertEqual(cb_resp.status_code, 201)
        self.assertEqual(CallbackTicket.objects.count(), 1)

    def test_thappu_and_correction_takes_priority_on_future_queries(self):
        thappu_resp = self.client.post(
            "/api/query",
            {"transcript": "thappu", "confidence": 0.9, "language": "ta"},
            format="json",
        )
        self.assertEqual(thappu_resp.status_code, 200)
        self.assertEqual(thappu_resp.json()["status"], "ask_correction")
        self.assertTrue(thappu_resp.json()["needs_correction"])

        corr_resp = self.client.post(
            "/api/corrections",
            {
                "phrase": "Coimbatore tomato rate",
                "wrong_intent": "disease",
                "correct_intent": "weather",
                "language": "ta",
            },
            format="json",
        )
        self.assertEqual(corr_resp.status_code, 201)
        self.assertEqual(Correction.objects.count(), 1)

        future_resp = self.client.post(
            "/api/query",
            {"transcript": "Coimbatore tomato rate", "confidence": 0.9, "language": "ta"},
            format="json",
        )
        self.assertEqual(future_resp.status_code, 200)
        self.assertEqual(future_resp.json()["intent"], "weather")
        self.assertEqual(future_resp.json()["intent_source"], "correction")

    def test_safety_alert_and_photo_upload(self):
        safety_resp = self.client.post(
            "/api/query",
            {"transcript": "Marundhu kudichu vaanthi varudhu", "confidence": 0.9, "language": "ta"},
            format="json",
        )
        self.assertEqual(safety_resp.status_code, 200)
        self.assertTrue(safety_resp.json()["safety_alert"])
        self.assertIn("1800-180-1551", safety_resp.json()["answer"])

        img = SimpleUploadedFile("leaf.jpg", b"\xff\xd8\xff\xe0test-jpeg", content_type="image/jpeg")
        photo_resp = self.client.post(
            "/api/query",
            {
                "transcript": "tomato yellow spots",
                "confidence": "0.95",
                "language": "ta",
                "photo": img,
            },
            format="multipart",
        )
        self.assertEqual(photo_resp.status_code, 200)
        body = photo_resp.json()
        self.assertEqual(body["intent"], "disease")
        self.assertIsNotNone(body["photo_url"])
        self.assertIn("படம் கிடைச்சுது", body["answer"])
        self.assertFalse(body["photo_analyzed"])
        self.assertEqual(Query.objects.filter(pk=body["query_id"]).count(), 1)

    def test_transliterated_onion_rate_in_tamil_script(self):
        resp = self.client.post(
            "/api/query",
            {
                "transcript": "வாட் இஸ் த ரேட் ஆஃப் ஆனியன் இன் கோயம்புத்தூர்?",
                "confidence": 0.85,
                "language": "ta",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["intent"], "price")
        self.assertEqual(body["data"]["crop"], "onion")
        self.assertEqual(body["data"]["district"], "Coimbatore")
        self.assertIn("வெங்காயம்", body["answer"])

    def test_tamil_inflected_onion_price_not_tomato(self):
        resp = self.client.post(
            "/api/query",
            {
                "transcript": "இன்று வெங்காய விலை எவ்வளவு?",
                "confidence": 0.9,
                "language": "ta",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["intent"], "price")
        self.assertEqual(body["data"]["crop"], "onion")
        self.assertIn("வெங்காயம்", body["answer"])
        self.assertNotIn("தக்காளி", body["answer"])

    @override_settings(MANDI_API_KEY="test-mandi-key")
    @patch("core.services.mandi._fetch_agmark")
    def test_tamil_potato_price_queries_potato_never_tomato(self, mock_agmark):
        mock_agmark.return_value = [
            {"market": "Coimbatore", "district": "Coimbatore", "modal_price": "3200", "min_price": "3000", "max_price": "3400"}
        ]
        resp = self.client.post(
            "/api/query",
            {
                "transcript": "இன்று உருளைக்கிழங்கு விலை எவ்வளவு?",
                "confidence": 0.9,
                "language": "ta",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["intent"], "price")
        self.assertEqual(body["data"]["crop"], "potato")
        self.assertFalse(body["demo"])
        self.assertIn("உருளைக்கிழங்கு", body["answer"])
        self.assertNotIn("தக்காளி", body["answer"])

        # Even if Agmarknet returns no records, never silently substitute tomato.
        from core.services import mandi as mandi_svc
        mandi_svc._LIVE_CACHE.clear()
        mock_agmark.return_value = []
        resp_empty = self.client.post(
            "/api/query",
            {
                "transcript": "இன்று உருளைக்கிழங்கு விலை எவ்வளவு?",
                "confidence": 0.9,
                "language": "ta",
            },
            format="json",
        )
        self.assertEqual(resp_empty.status_code, 200)
        body_empty = resp_empty.json()
        self.assertIn("உருளைக்கிழங்கு", body_empty["answer"])
        self.assertNotIn("தக்காளி", body_empty["answer"])

    @override_settings(SARVAM_API_KEY="test-sarvam-key")
    @patch("core.services.sarvam.text_to_speech", return_value="dGVzdA==")
    @patch("requests.post")
    def test_photo_question_uses_multimodal_vision_answer(self, mock_post, _mock_tts):
        vision_resp = MagicMock()
        vision_resp.raise_for_status.return_value = None
        vision_resp.json.return_value = {
            "choices": [{"message": {"content": "இது கீரை இலை, ஆரோக்கியமாக உள்ளது. வேற ஏதாவது கேள்வி இருக்கா?"}}]
        }
        mock_post.return_value = vision_resp

        img = SimpleUploadedFile("spinach.png", b"\x89PNG\r\n\x1a\nfake", content_type="image/png")
        resp = self.client.post(
            "/api/query",
            {"transcript": "what leaf is this", "confidence": "0.95", "language": "ta", "photo": img},
            format="multipart",
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertTrue(body["photo_analyzed"])
        self.assertEqual(body["intent_source"], "vision")
        self.assertIn("கீரை இலை", body["answer"])

    def test_organic_guide_endpoint_returns_recipes_and_companions(self):
        resp = self.client.get("/api/organic-guide?lang=ta")
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["language"], "ta")
        self.assertGreaterEqual(len(body["recipes"]), 6)
        self.assertGreaterEqual(len(body["companions"]), 8)

        soil_resp = self.client.get("/api/organic-guide?lang=hi&category=soil")
        self.assertEqual(soil_resp.status_code, 200)
        soil_recipes = soil_resp.json()["recipes"]
        self.assertTrue(soil_recipes)
        self.assertTrue(all(r["category"] == "soil" for r in soil_recipes))

    @override_settings(SARVAM_API_KEY="test-sarvam-key")
    @patch("core.services.sarvam.text_to_speech", return_value="dGVzdA==")
    @patch("requests.post")
    def test_sarvam_chat_answers_open_ended_and_guards_dosage(self, mock_post, _mock_tts):
        ai_resp = MagicMock()
        ai_resp.raise_for_status.return_value = None
        ai_resp.json.return_value = {
            "choices": [{"message": {"content": "தொழுஉரம் மண்ணின் வளத்தை அதிகரிக்கும். வேற ஏதாவது கேள்வி இருக்கா?"}}]
        }
        mock_post.return_value = ai_resp

        resp = self.client.post(
            "/api/query",
            {"transcript": "மண் வளத்தை எப்படி அதிகரிப்பது?", "confidence": 0.9, "language": "ta"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertEqual(body["status"], "answered")
        self.assertEqual(body["intent_source"], "sarvam")
        self.assertFalse(body["demo"])
        self.assertIn("தொழுஉரம்", body["answer"])

        # If AI ever emits a chemical dosage (e.g. "5 ml"), reject it and fall back to safe local knowledge.
        bad_resp = MagicMock()
        bad_resp.raise_for_status.return_value = None
        bad_resp.json.return_value = {
            "choices": [{"message": {"content": "Mix 5 ml chemical per litre."}}]
        }
        mock_post.return_value = bad_resp

        resp2 = self.client.post(
            "/api/query",
            {"transcript": "தக்காளி இலையில் மஞ்சள் புள்ளி இருக்கு", "confidence": 0.95, "language": "ta"},
            format="json",
        )
        self.assertEqual(resp2.status_code, 200)
        body2 = resp2.json()
        self.assertEqual(body2["intent"], "disease")
        self.assertNotIn("5 ml", body2["answer"])
        self.assertIn("வேளாண் அலுவலரைக்", body2["answer"])

    def test_english_query_and_organic_guide_support(self):
        # Disease query in English
        resp_d = self.client.post(
            "/api/query",
            {"transcript": "yellow spots on tomato leaves", "confidence": 0.95, "language": "en"},
            format="json",
        )
        self.assertEqual(resp_d.status_code, 200)
        body_d = resp_d.json()
        self.assertEqual(body_d["language"], "en")
        self.assertEqual(body_d["intent"], "disease")
        self.assertEqual(body_d["speech"]["speech_language"], "en-IN")
        self.assertIn("early blight", body_d["answer"])

        # Mandi price & weather in English
        resp_p = self.client.post(
            "/api/query",
            {"transcript": "Coimbatore tomato rate", "confidence": 0.95, "language": "en"},
            format="json",
        )
        self.assertEqual(resp_p.status_code, 200)
        self.assertEqual(resp_p.json()["language"], "en")
        self.assertIn("Tomato price per quintal", resp_p.json()["answer"])

        resp_w = self.client.post(
            "/api/query",
            {"transcript": "Coimbatore weather forecast", "confidence": 0.95, "language": "en"},
            format="json",
        )
        self.assertEqual(resp_w.status_code, 200)
        self.assertIn("Coimbatore weather.", resp_w.json()["answer"])

        # Reminder in English
        resp_r = self.client.post(
            "/api/query",
            {"transcript": "Remind me tomorrow morning 7am to water tomato", "confidence": 0.95, "language": "en"},
            format="json",
        )
        self.assertEqual(resp_r.status_code, 200)
        self.assertEqual(resp_r.json()["intent"], "reminder")
        self.assertIn("remind you", resp_r.json()["answer"].lower())

        # Organic guide in English
        org = self.client.get("/api/organic-guide?lang=en")
        self.assertEqual(org.status_code, 200)
        org_body = org.json()
        self.assertEqual(org_body["language"], "en")
        self.assertEqual(org_body["recipes"][0]["title"], "Jeevamrutham (Soil Booster)")
        self.assertEqual(org_body["companions"][0]["crop_name"], "Tomato")

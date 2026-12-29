import os
import json
from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO, StringIO
from unittest.mock import MagicMock, patch
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase
from PIL import Image

from hotel.models import AssistantKnowledge, Booking, Category, ExtraService, FAQ, Product


class HealthApiTests(TestCase):
    def test_health_is_ok(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"ok": True})


class BookingApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_luna", stdout=StringIO())

    def submit(self, **options):
        check_in = date.today() + timedelta(days=3)
        check_out = check_in + timedelta(days=2)
        return self.client.post(
            "/api/bookings/",
            data={
                "check_in": check_in.isoformat(),
                "check_out": check_out.isoformat(),
                "service": "comfortable-boarding",
                "owner_name": "Anna Sargsyan",
                "phone": "+374 00 00 00 00",
                "email": "anna@example.com",
                "pet_name": "Bonnie",
                "pet_type": "Dog",
                **options,
            },
            content_type="application/json",
        )

    def book(self, **options):
        response = self.submit(**options)
        self.assertEqual(response.status_code, 201)
        payload = response.json()
        self.assertEqual(payload["nights"], 2)
        return payload

    def test_pickup_requires_an_explicit_answer(self):
        for options in ({}, {"pickup_requested": None}, {"pickup_requested": "false"}):
            with self.subTest(options=options):
                response = self.submit(**options)
                self.assertEqual(response.status_code, 400)
                self.assertIn("pickup_requested", response.json()["fields"])
        self.assertFalse(Booking.objects.exists())


    def test_self_dropoff_is_free(self):
        payload = self.book(pickup_requested=False, extras=["pet-taxi"])
        self.assertEqual(payload["estimated_total_amd"], 0)
        booking = Booking.objects.get(pk=payload["id"])
        self.assertEqual(booking.service, "comfortable-boarding")
        self.assertFalse(booking.extras.exists())

    def test_pickup_is_charged_once_alongside_other_extras(self):
        extras = self.client.get("/api/extras/").json()["extras"]
        pickup = next(item for item in extras if item["slug"] == "pet-taxi")
        self.assertEqual(pickup["price_amd"], 1000)
        payload = self.book(pickup_requested=True, extras=["private-walk"])
        booking = Booking.objects.get(pk=payload["id"])
        self.assertEqual(payload["estimated_total_amd"], 4000 + 1000)
        self.assertEqual(booking.estimated_total_amd, payload["estimated_total_amd"])
        self.assertTrue(booking.extras.filter(slug="pet-taxi").exists())

    def test_pickup_uses_current_service_price(self):
        ExtraService.objects.filter(slug="pet-taxi").update(price_amd=8000)
        payload = self.book(pickup_requested=True)
        self.assertEqual(payload["estimated_total_amd"], 8000)

    def test_unavailable_pickup_does_not_create_booking(self):
        ExtraService.objects.filter(slug="pet-taxi").delete()
        response = self.submit(pickup_requested=True)
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Booking.objects.exists())

    def test_booking_rejects_past_dates_and_unknown_extras(self):
        yesterday = date.today() - timedelta(days=1)
        response = self.submit(
            check_in=yesterday.isoformat(),
            check_out=(yesterday + timedelta(days=2)).isoformat(),
            pickup_requested=False,
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Booking.objects.exists())

        response = self.submit(pickup_requested=False, extras=["missing-service"])
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Booking.objects.exists())

    def test_booking_rejects_invalid_email_and_non_object_json(self):
        response = self.submit(pickup_requested=False, email="not-an-email")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Booking.objects.exists())

        response = self.client.post("/api/bookings/", data="[]", content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_seeded_reviews_are_available(self):
        response = self.client.get("/api/reviews/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["reviews"]), 3)


class ShopApiAndAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Toys", slug="toys")
        cls.hidden_category = Category.objects.create(name="Hidden", slug="hidden", is_active=False)
        cls.featured = Product.objects.create(
            name="Soft ball", slug="soft-ball", description="A soft play ball.", short_description="Gentle indoor play.",
            price="1200.00", category=cls.category, suitable_for=Product.SuitableFor.BOTH,
            rating="4.5", stock_quantity=8, is_available=True, is_featured=True,
        )
        Product.objects.create(
            name="Hidden toy", slug="hidden-toy", description="Not public.", short_description="Hidden item.",
            price="500.00", category=cls.category, is_available=False,
        )
        Product.objects.create(
            name="Inactive category item", slug="inactive-category-item", description="Not public.", short_description="Hidden category.",
            price="700.00", category=cls.hidden_category, is_available=True,
        )

    def test_public_product_api_filters_search_and_orders(self):
        response = self.client.get("/api/products/?search=soft&ordering=-price")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["results"][0]["id"], self.featured.id)
        self.assertEqual(self.client.get("/api/products/").json()["count"], 1)
        categories = self.client.get("/api/categories/").json()
        self.assertEqual(len(categories), 1)
        self.assertEqual(self.client.get(f"/api/products/{self.featured.id}/").status_code, 200)
        self.assertEqual(self.client.get("/api/products/99999/").status_code, 404)

    def test_product_api_is_read_only_for_everyone(self):
        response = self.client.post("/api/products/", data={"name": "No"})
        self.assertEqual(response.status_code, 405)

    def test_admin_can_create_product_with_uploaded_image(self):
        image_bytes = BytesIO()
        Image.new("RGB", (2, 2), color="orange").save(image_bytes, format="PNG")
        image = SimpleUploadedFile("treat.png", image_bytes.getvalue(), content_type="image/png")
        user = get_user_model().objects.create_superuser("shop-admin", "admin@example.com", "test-password")
        self.client.force_login(user)
        response = self.client.post("/admin/hotel/product/add/", {
            "name": "Luna treat", "slug": "luna-treat", "category": self.category.pk,
            "suitable_for": "dog", "short_description": "A little reward.",
            "description": "A tasty treat for a good day.", "price": "900.00", "discount_price": "",
            "rating": "4.0", "stock_quantity": "12", "is_available": "on", "is_featured": "on", "image": image,
            "additional_images-TOTAL_FORMS": "0", "additional_images-INITIAL_FORMS": "0",
            "additional_images-MIN_NUM_FORMS": "0", "additional_images-MAX_NUM_FORMS": "1000",
        })
        self.assertEqual(response.status_code, 302, response.content.decode(errors="ignore")[:500])
        product = Product.objects.get(slug="luna-treat")
        self.assertTrue(product.image.name, product.image.name)
        self.assertEqual(product.rating, 4)
        self.assertTrue(product.is_featured)
        response = self.client.post(f"/admin/hotel/product/{product.pk}/change/", {
            "name": "Luna treat", "slug": "luna-treat", "category": self.category.pk,
            "suitable_for": "dog", "short_description": "A little reward.",
            "description": "A tasty treat for a good day.", "price": "900.00", "discount_price": "750.00",
            "rating": "4.7", "stock_quantity": "9", "is_available": "on",
            "additional_images-TOTAL_FORMS": "0", "additional_images-INITIAL_FORMS": "0",
            "additional_images-MIN_NUM_FORMS": "0", "additional_images-MAX_NUM_FORMS": "1000",
        })
        self.assertEqual(response.status_code, 302)
        product.refresh_from_db()
        self.assertEqual(product.rating, Decimal("4.7"))
        self.assertEqual(product.discount_price, Decimal("750.00"))
        response = self.client.post(f"/admin/hotel/product/{product.pk}/delete/", {"post": "yes"})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Product.objects.filter(pk=product.pk).exists())


class AssistantApiTests(TestCase):
    def setUp(self):
        self.provider_environment = patch.dict(os.environ, {"OPENAI_API_KEY": "test-only-key", "OPENAI_MODEL": "gpt-6-luna"})
        self.provider_environment.start()

    def tearDown(self):
        self.provider_environment.stop()

    @staticmethod
    def stream_body(response):
        return b"".join(response.streaming_content).decode("utf-8")

    @patch.dict("os.environ", {"OPENAI_API_KEY": "test-only-key", "OPENAI_MODEL": "gpt-6-luna"})
    @patch("hotel.assistant.OpenAI")
    def test_sdk_uses_required_model_and_streaming_responses_api(self, openai):
        from types import SimpleNamespace
        from hotel.assistant import responses_stream
        response = SimpleNamespace(output=[])
        openai.return_value.responses.create.return_value = iter([
            SimpleNamespace(type="response.output_text.delta", delta="Hello"),
            SimpleNamespace(type="response.completed", response=response),
        ])
        messages = [{"role": "system", "content": "Business rules."}, {"role": "user", "content": "Hello"}]
        self.assertEqual(list(responses_stream(messages, [], lambda name, args: {})), ["Hello"])
        kwargs = openai.return_value.responses.create.call_args.kwargs
        self.assertEqual(kwargs["model"], "gpt-6-luna")
        self.assertTrue(kwargs["stream"])
        self.assertFalse(kwargs["store"])
        self.assertEqual(kwargs["instructions"], "Business rules.")

    @patch.dict("os.environ", {"OPENAI_API_KEY": "test-only-key", "OPENAI_MODEL": "gpt-6-luna"})
    @patch("hotel.assistant.OpenAI")
    def test_responses_function_call_uses_backend_tool_then_streams_final_answer(self, openai):
        from types import SimpleNamespace
        from hotel.assistant import responses_stream
        from hotel.assistant_api import BUSINESS_TOOLS
        function_call = MagicMock()
        function_call.type = "function_call"
        function_call.name = "list_hotel_services"
        function_call.arguments = "{}"
        function_call.call_id = "call_1"
        function_call.model_dump.return_value = {"type": "function_call", "name": "list_hotel_services", "call_id": "call_1"}
        first = SimpleNamespace(output=[function_call])
        second = SimpleNamespace(output=[])
        openai.return_value.responses.create.side_effect = [
            iter([SimpleNamespace(type="response.completed", response=first)]),
            iter([
                SimpleNamespace(type="response.output_text.delta", delta="Current services."),
                SimpleNamespace(type="response.completed", response=second),
            ]),
        ]
        execute_tool = MagicMock(return_value={"services": [{"name": "Walk", "price_amd": 2000}]})
        messages = [{"role": "system", "content": "Rules."}, {"role": "user", "content": "What services?"}]
        self.assertEqual(list(responses_stream(messages, BUSINESS_TOOLS, execute_tool)), ["Current services."])
        execute_tool.assert_called_once_with("list_hotel_services", {})
        followup_input = openai.return_value.responses.create.call_args_list[1].kwargs["input"]
        self.assertTrue(any(item.get("type") == "function_call_output" for item in followup_input))

    def test_availability_tool_never_confirms_capacity_or_exposes_booking_details(self):
        from hotel.assistant_api import execute_business_tool
        check_in = date.today() + timedelta(days=10)
        check_out = check_in + timedelta(days=2)
        Booking.objects.create(
            check_in=check_in, check_out=check_out, owner_name="Private Guest", phone="+37400000000",
            email="private@example.com", pet_name="Private Pet", pet_type="Dog", service="comfortable-boarding",
            nights=2, estimated_total_amd=0,
        )
        result = execute_business_tool("check_availability_records", {
            "check_in": check_in.isoformat(), "check_out": check_out.isoformat(), "room_slug": "",
        })
        self.assertFalse(result["availability_confirmed"])
        self.assertEqual(result["overlapping_booking_requests"], 1)
        self.assertNotIn("Private Guest", json.dumps(result))

    @patch.dict("os.environ", {"OPENAI_API_KEY": "test-only-key", "OPENAI_MODEL": "gpt-5"})
    def test_wrong_model_is_rejected_without_fallback(self):
        from hotel.assistant import AssistantUnavailable, validate_configuration
        with self.assertRaisesRegex(AssistantUnavailable, "exactly gpt-6-luna"):
            validate_configuration()

    def test_chat_uses_current_active_knowledge_and_passes_follow_up_history(self):
        AssistantKnowledge.objects.create(title="Pet requirements", category="requirements", content="Pets need current vaccinations.")
        AssistantKnowledge.objects.create(title="Draft", category="policy", content="Not approved.", is_active=False)
        FAQ.objects.create(question="Are vaccinations needed?", answer="Current vaccinations are required.")
        response_answer = "Vaccinations should be current."
        history = [{"role": "user", "content": "I have a dog."}, {"role": "assistant", "content": "Welcome."}]
        conversation_id = str(uuid4())
        def fake_stream(messages, tools, execute_tool):
            fake_stream.messages = messages
            yield "Vaccinations "
            yield "should be current."

        with patch("hotel.assistant_api.assistant.responses_stream", side_effect=fake_stream) as provider:
            response = self.client.post("/api/assistant/chat/", {
                "message": "Are vaccinations needed?", "conversation_id": conversation_id, "history": history,
            }, content_type="application/json")
            body = self.stream_body(response)
        self.assertEqual(response.status_code, 200)
        self.assertIn('"conversation_id": "' + conversation_id, body)
        self.assertIn("Vaccinations ", body)
        self.assertIn('event:done', body)
        sent_messages = fake_stream.messages
        self.assertIn("Pets need current vaccinations.", sent_messages[0]["content"])
        self.assertIn("Are vaccinations needed?", sent_messages[0]["content"])
        self.assertNotIn("Not approved.", sent_messages[0]["content"])
        self.assertEqual(sent_messages[-3:-1], history)

    def test_chat_rejects_invalid_messages_and_conversation_ids(self):
        self.assertEqual(self.client.post("/api/assistant/chat/", {}, content_type="application/json").status_code, 400)
        response = self.client.post("/api/assistant/chat/", {
            "message": "Hello", "conversation_id": "someone-elses-id",
        }, content_type="application/json")
        self.assertEqual(response.status_code, 400)

    @patch.dict("os.environ", {"OPENAI_API_KEY": ""})
    def test_missing_provider_key_returns_error_without_fake_answer(self):
        response = self.client.post("/api/assistant/chat/", {"message": "Hello"}, content_type="application/json")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("answer", response.json())

    def test_provider_failure_returns_safe_error(self):
        from hotel.assistant import AssistantProviderError
        with patch("hotel.assistant_api.assistant.responses_stream", side_effect=AssistantProviderError("provider failed")):
            response = self.client.post("/api/assistant/chat/", {"message": "Hello"}, content_type="application/json")
            body = self.stream_body(response)
        self.assertEqual(response.status_code, 200)
        self.assertIn('event:error', body)
        self.assertNotIn("provider failed", body)

    def test_chat_is_rate_limited_per_client_ip(self):
        with patch("hotel.assistant_api.assistant.responses_stream", return_value=iter(["Hello"])):
            statuses = [
                self.client.post(
                    "/api/assistant/chat/", {"message": f"Hello {index}"}, content_type="application/json",
                    HTTP_X_REAL_IP="192.0.2.72",
                ).status_code
                for index in range(13)
            ]
        self.assertEqual(statuses[:12], [200] * 12)
        self.assertEqual(statuses[12], 429)

    def test_conversation_history_is_never_loaded_for_another_browser(self):
        conversation_id = str(uuid4())
        other_browser = Client()
        with patch("hotel.assistant_api.assistant.responses_stream", return_value=iter(["Hello"])) as provider:
            first_response = self.client.post("/api/assistant/chat/", {
                "message": "My pet is called Muffin.", "conversation_id": conversation_id,
            }, content_type="application/json")
            self.stream_body(first_response)
            second_response = other_browser.post("/api/assistant/chat/", {
                "message": "What do you know about my pet?", "conversation_id": conversation_id,
            }, content_type="application/json")
            self.stream_body(second_response)
        other_browser_messages = provider.call_args_list[1].args[0]
        self.assertNotIn("Muffin", " ".join(item["content"] for item in other_browser_messages))

    def test_admin_can_manage_assistant_knowledge(self):
        user = get_user_model().objects.create_superuser("knowledge-admin", "knowledge@example.com", "test-password")
        self.client.force_login(user)
        response = self.client.post("/admin/hotel/assistantknowledge/add/", {
            "title": "Arrival window", "category": "booking", "content": "Check-in time is confirmed by phone.", "is_active": "on",
        })
        self.assertEqual(response.status_code, 302, response.content.decode(errors="ignore")[:500])
        knowledge = AssistantKnowledge.objects.get(title="Arrival window")
        self.assertTrue(knowledge.is_active)
        self.assertContains(self.client.get(f"/admin/hotel/assistantknowledge/{knowledge.pk}/change/"), "Check-in time is confirmed")

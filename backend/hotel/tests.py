from datetime import date, timedelta
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from hotel.models import Booking, ExtraService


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

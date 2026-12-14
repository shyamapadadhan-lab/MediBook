from datetime import timedelta

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from .models import Appointment, Doctor


class BookingTests(TestCase):
    fixtures = ["doctors"]

    def setUp(self):
        # The first sample doctor works on Mondays. Always pick a future Monday.
        today = timezone.localdate()
        monday = today + timedelta(days=7 - today.weekday())
        self.data = {
            "patient_name": "Demo Patient",
            "phone": "0123456789",
            "appointment_date": monday.isoformat(),
            "time_slot": "10:00:00",
        }

    def test_pages(self):
        self.assertContains(self.client.get("/"), "Dr. Aarav Mehta")
        self.assertContains(self.client.get("/book/1/"), "10:00 AM")
        self.assertEqual(self.client.get("/book/999/").status_code, 404)

    def test_booking_and_search(self):
        response = self.client.post("/book/1/", self.data, follow=True)
        self.assertContains(response, "Pending")
        response = self.client.post("/my-appointments/", {"phone": "1111111111"}, follow=True)
        self.assertNotContains(response, "Demo Patient")
        response = self.client.post("/my-appointments/", {"phone": self.data["phone"]}, follow=True)
        self.assertContains(response, "Demo Patient")

    def test_invalid_data(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        for field, value in [
            ("appointment_date", yesterday.isoformat()),
            ("appointment_date", "invalid"),
            ("time_slot", "13:30:00"),
            ("phone", "1234"),
            ("patient_name", ""),
        ]:
            data = self.data.copy()
            data[field] = value
            response = self.client.post("/book/1/", data)
            self.assertTrue(response.context["form"].errors)
        self.assertFalse(Appointment.objects.exists())

    def test_unavailable_day(self):
        response = self.client.post("/book/2/", self.data)
        self.assertContains(response, "unavailable on Monday")

    def test_duplicate_and_cancellation(self):
        self.client.post("/book/1/", self.data)
        visit = Appointment.objects.get()
        for status in ["Pending", "Confirmed"]:
            visit.status = status
            visit.save()
            response = self.client.post("/book/1/", self.data)
            self.assertContains(response, "already booked")
        self.assertEqual(Appointment.objects.count(), 1)
        self.client.post(f"/cancel/{visit.id}/")
        visit.refresh_from_db()
        self.assertEqual(visit.status, "Cancelled")
        self.client.post("/book/1/", self.data)
        self.assertEqual(Appointment.objects.filter(status="Pending").count(), 1)

    def test_cancel_requires_post_and_matching_search(self):
        self.client.post("/book/1/", self.data)
        url = f"/cancel/{Appointment.objects.get().id}/"
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post("/my-appointments/", {"phone": "1111111111"})
        self.assertEqual(self.client.post(url).status_code, 404)

    def test_database_constraint(self):
        Appointment.objects.create(doctor_id=1, **self.data)
        Appointment.objects.create(doctor_id=3, **self.data)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Appointment.objects.create(doctor_id=1, **self.data)

    def test_admin(self):
        self.client.force_login(User.objects.create_superuser("tester"))
        self.client.post("/admin/appointments/doctor/add/", {
            "name": "Dr. Demo", "specialization": "Dentist",
            "available_days": "monday, friday", "consultation_fee": "500",
        })
        self.assertEqual(Doctor.objects.get(name="Dr. Demo").available_days, "Monday, Friday")
        self.client.post("/book/1/", self.data)
        visit = Appointment.objects.get()
        data = self.data.copy()
        data.update(doctor=1, status="Confirmed")
        self.client.post(f"/admin/appointments/appointment/{visit.id}/change/", data)
        visit.refresh_from_db()
        self.assertEqual(visit.status, "Confirmed")

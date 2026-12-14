from datetime import time

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Each visit takes half an hour. Leave a lunch break from 1 to 2 PM.
SLOTS = []
for hour in [10, 11, 12, 14, 15, 16]:
    for minute in [0, 30]:
        slot = time(hour, minute)
        SLOTS.append((slot, slot.strftime("%I:%M %p")))


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    available_days = models.CharField(
        max_length=100, help_text="Use full names separated by commas, e.g. Monday, Wednesday, Friday"
    )
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)

    def clean(self):
        days = self.available_days.split(",")
        for day in days:
            if day.strip().title() not in DAYS:
                raise ValidationError({"available_days": "Enter valid weekday names."})
        self.available_days = ", ".join(day.strip().title() for day in days)

    def __str__(self):
        return self.name


class Appointment(models.Model):
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Cancelled", "Cancelled"),
    ]
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT)
    patient_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10, validators=[
        RegexValidator(r"^[0-9]{10}$", "Enter a 10-digit phone number.")
    ])
    appointment_date = models.DateField()
    time_slot = models.TimeField(choices=SLOTS)
    symptoms = models.TextField(blank=True, max_length=1000)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # SQLite also checks this rule if two patients submit at the same time.
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date", "time_slot"],
                condition=~models.Q(status="Cancelled"),
                name="one_active_appointment_per_slot",
                violation_error_message="This time slot is already booked. Please choose another.",
            )
        ]

    def can_cancel(self):
        now = timezone.localtime()
        if self.status == "Cancelled":
            return False
        return self.appointment_date > now.date() or (
            self.appointment_date == now.date() and self.time_slot > now.time()
        )

    def clean(self):
        # Both the booking form and Django admin use these checks.
        if self.status == "Cancelled" or not self.doctor_id or not self.appointment_date:
            return
        weekday = DAYS[self.appointment_date.weekday()]
        if weekday not in self.doctor.available_days.split(", "):
            raise ValidationError({"appointment_date": "The doctor is unavailable on " + weekday + "."})
        if self.time_slot and not self.can_cancel():
            raise ValidationError("Please choose a future date and time.")

    def __str__(self):
        return f"{self.patient_name} with {self.doctor} on {self.appointment_date}"

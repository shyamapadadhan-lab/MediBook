from django.contrib import messages
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BookingForm
from .models import Appointment, DAYS, Doctor


def home(request):
    doctors = Doctor.objects.all().order_by("id")
    return render(request, "home.html", {"doctors": doctors, "weekdays": DAYS})


def book(request, doctor_id):
    doctor = get_object_or_404(Doctor, pk=doctor_id)
    appointment = Appointment(doctor=doctor)
    data = request.POST if request.method == "POST" else None
    form = BookingForm(data, instance=appointment)

    if form.is_valid():
        slot = Appointment.objects.filter(
            doctor=doctor,
            appointment_date=appointment.appointment_date,
            time_slot=appointment.time_slot,
        ).exclude(status="Cancelled")

        if slot.exists():
            form.add_error("time_slot", "This time slot is already booked. Please choose another.")
        else:
            try:
                form.save()
            except IntegrityError:
                # Two patients may submit the same slot before either booking is saved.
                if not slot.exists():
                    raise
                form.add_error("time_slot", "Someone just booked this slot. Please choose another.")
            else:
                request.session["phone"] = appointment.phone
                messages.success(request, "Your booking is pending confirmation.")
                return redirect("my_appointments")

    form.fields["appointment_date"].widget.attrs["min"] = timezone.localdate().isoformat()
    return render(request, "book_appointment.html", {"doctor": doctor, "form": form})


def my_appointments(request):
    # Keep the phone number out of the URL and remember it after cancellation.
    if request.method == "POST":
        phone = request.POST.get("phone", "").strip()
        request.session.pop("phone", None)
        if len(phone) == 10 and phone.isascii() and phone.isdigit():
            request.session["phone"] = phone
        else:
            messages.error(request, "Enter a 10-digit phone number.")
        return redirect("my_appointments")

    phone = request.session.get("phone")
    visits = []
    if phone:
        visits = Appointment.objects.select_related("doctor").filter(phone=phone)
        visits = visits.order_by("-appointment_date", "time_slot")
    return render(request, "my_appointments.html", {"phone": phone, "visits": visits})


@require_POST
def cancel(request, appointment_id):
    visit = get_object_or_404(Appointment, pk=appointment_id, phone=request.session.get("phone"))
    if visit.can_cancel():
        visit.status = "Cancelled"
        visit.save(update_fields=["status"])
        messages.success(request, "Appointment cancelled.")
    else:
        messages.error(request, "This appointment cannot be cancelled.")
    return redirect("my_appointments")

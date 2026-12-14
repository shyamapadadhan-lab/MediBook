from django.contrib import admin

from .models import Appointment, Doctor


class DoctorAdmin(admin.ModelAdmin):
    list_display = ["name", "specialization", "available_days", "consultation_fee"]
    search_fields = ["name", "specialization"]


class AppointmentAdmin(admin.ModelAdmin):
    list_display = ["patient_name", "phone", "doctor", "appointment_date", "time_slot", "status"]
    list_filter = ["status", "doctor", "appointment_date"]
    search_fields = ["patient_name", "phone"]
    ordering = ["-appointment_date", "time_slot"]


admin.site.site_header = "MediBook Administration"
admin.site.register(Doctor, DoctorAdmin)
admin.site.register(Appointment, AppointmentAdmin)

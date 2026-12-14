from django import forms

from .models import Appointment


# Only expose patient fields. The view sets the doctor and the model sets the status.
class BookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["patient_name", "phone", "appointment_date", "time_slot", "symptoms"]
        widgets = {
            "appointment_date": forms.DateInput(attrs={"type": "date"}),
            "phone": forms.TextInput(attrs={"type": "tel", "pattern": "[0-9]{10}"}),
            "symptoms": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {"phone": "Phone number", "time_slot": "Time (IST)", "symptoms": "Symptoms (optional)"}

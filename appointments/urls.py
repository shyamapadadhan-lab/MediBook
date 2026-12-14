from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("book/<int:doctor_id>/", views.book, name="book"),
    path("my-appointments/", views.my_appointments, name="my_appointments"),
    path("cancel/<int:appointment_id>/", views.cancel, name="cancel"),
]

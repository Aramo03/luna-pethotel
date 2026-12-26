from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health),
    path("rooms/", views.rooms),
    path("rooms/<slug:slug>/", views.room_detail),
    path("reviews/", views.reviews),
    path("faqs/", views.faqs),
    path("extras/", views.extras),
    path("bookings/", views.create_booking),
    path("contact/", views.create_contact),
]

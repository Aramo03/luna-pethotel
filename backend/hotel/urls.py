from django.urls import path
from rest_framework.routers import DefaultRouter

from .api import CategoryViewSet, ProductViewSet
from . import views
from .assistant_api import AssistantChatView

router = DefaultRouter()
router.register("products", ProductViewSet, basename="product")
router.register("categories", CategoryViewSet, basename="category")

urlpatterns = router.urls + [
    path("health/", views.health),
    path("assistant/chat/", AssistantChatView.as_view(), name="assistant-chat"),
    path("rooms/", views.rooms),
    path("rooms/<slug:slug>/", views.room_detail),
    path("reviews/", views.reviews),
    path("faqs/", views.faqs),
    path("extras/", views.extras),
    path("bookings/", views.create_booking),
    path("contact/", views.create_contact),
]

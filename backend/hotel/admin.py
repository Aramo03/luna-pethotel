from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin
from unfold.contrib.filters.admin import RangeDateFilter, RangeDateTimeFilter
from unfold.decorators import display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import Booking, ContactMessage, ExtraService, FAQ, Review, Room

SERVICE_LABELS = {
    "comfortable-boarding": _("Comfortable Boarding"),
    "daily-walks": _("Daily Walks"),
    "grooming-spa": _("Grooming & Spa"),
    "healthy-meals": _("Healthy Meals"),
    "play-social-time": _("Play & Social Time"),
    "veterinary-support": _("Veterinary Support"),
}

admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


@admin.register(Room)
class RoomAdmin(ModelAdmin):
    list_display = ("display_room", "price_usd", "is_popular", "sort_order")
    list_filter = ("is_popular",)
    search_fields = ("name", "slug", "summary", "features")
    ordering = ("sort_order",)
    prepopulated_fields = {"slug": ("name",)}
    warn_unsaved_form = True
    fieldsets = (
        (_("Room"), {"fields": ("name", "slug", "eyebrow", "is_popular", "sort_order")}),
        (_("Stay details"), {"fields": ("summary", "features", "detail_intro", "price_usd", "photo")}),
    )

    @display(description=_("Room"), header=True)
    def display_room(self, obj):
        return [obj.name, obj.eyebrow]


@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ("display_owner", "is_featured", "sort_order")
    list_filter = ("is_featured",)
    search_fields = ("owner_name", "pet_label", "quote")
    ordering = ("sort_order",)
    warn_unsaved_form = True

    @display(description=_("Owner"), header=True)
    def display_owner(self, obj):
        return [obj.owner_name, obj.pet_label]


@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = ("question", "sort_order")
    search_fields = ("question", "answer")
    ordering = ("sort_order",)
    warn_unsaved_form = True


@admin.register(ExtraService)
class ExtraServiceAdmin(ModelAdmin):
    list_display = ("name", "slug", "price_amd")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    warn_unsaved_form = True


@admin.register(Booking)
class BookingAdmin(ModelAdmin):
    list_display = (
        "display_guest",
        "display_service",
        "check_in",
        "check_out",
        "nights",
        "estimated_total_amd",
        "created_at",
    )
    list_filter = (
        "service",
        "pet_type",
        ("check_in", RangeDateFilter),
        ("created_at", RangeDateTimeFilter),
    )
    list_filter_submit = True
    search_fields = ("owner_name", "email", "phone", "pet_name", "service")
    readonly_fields = ("created_at",)
    filter_horizontal = ("extras",)
    date_hierarchy = "check_in"
    warn_unsaved_form = True
    fieldsets = (
        (_("Stay"), {"fields": ("check_in", "check_out", "service", "room", "nights")}),
        (_("Guest"), {"fields": ("owner_name", "phone", "email", "pet_name", "pet_type")}),
        (_("Extras"), {"fields": ("extras", "notes", "estimated_total_amd")}),
        (_("Record"), {"fields": ("created_at",)}),
    )

    @display(description=_("Guest"), header=True)
    def display_guest(self, obj):
        return [obj.owner_name, f"{obj.pet_name} · {obj.pet_type}"]

    @display(
        description=_("Service"),
        label={
            "comfortable-boarding": "info",
            "daily-walks": "success",
            "grooming-spa": "warning",
            "healthy-meals": "info",
            "play-social-time": "success",
            "veterinary-support": "danger",
        },
    )
    def display_service(self, obj):
        if not obj.service:
            return "-"
        return obj.service, SERVICE_LABELS.get(obj.service, obj.service)


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ("display_sender", "created_at")
    list_filter = (("created_at", RangeDateTimeFilter),)
    list_filter_submit = True
    search_fields = ("name", "email", "message")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)

    @display(description=_("Sender"), header=True)
    def display_sender(self, obj):
        return [obj.name, obj.email]

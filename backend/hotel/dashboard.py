from datetime import date, timedelta

from django.utils import timezone
from django.utils.translation import gettext as _

from .models import Booking, ContactMessage, FAQ, Review, Room


def environment_callback(request):
    return ["Luna", "success"]


def bookings_badge(request):
    return Booking.objects.count()


def messages_badge(request):
    return ContactMessage.objects.count()


def dashboard_callback(request, context):
    today = timezone.localdate()
    week_ago = timezone.now() - timedelta(days=7)
    upcoming = Booking.objects.filter(check_in__gte=today).order_by("check_in", "id")
    staying = Booking.objects.filter(check_in__lte=today, check_out__gt=today)
    bookings_week = Booking.objects.filter(created_at__gte=week_ago).count()
    messages_week = ContactMessage.objects.filter(created_at__gte=week_ago).count()

    context.update(
        {
            "luna_stats": [
                {
                    "label": _("Bookings"),
                    "value": Booking.objects.count(),
                    "hint": _("%(count)s this week") % {"count": bookings_week},
                    "icon": "calendar_month",
                },
                {
                    "label": _("Upcoming stays"),
                    "value": upcoming.count(),
                    "hint": _("%(count)s currently staying") % {"count": staying.count()},
                    "icon": "pets",
                },
                {
                    "label": _("Messages"),
                    "value": ContactMessage.objects.count(),
                    "hint": _("%(count)s this week") % {"count": messages_week},
                    "icon": "mail",
                },
                {
                    "label": _("Rooms"),
                    "value": Room.objects.count(),
                    "hint": _("%(reviews)s reviews · %(faqs)s FAQs")
                    % {"reviews": Review.objects.count(), "faqs": FAQ.objects.count()},
                    "icon": "cottage",
                },
            ],
            "luna_recent_bookings": Booking.objects.order_by("-created_at")[:6],
            "luna_upcoming_bookings": upcoming[:6],
            "luna_recent_messages": ContactMessage.objects.order_by("-created_at")[:5],
            "luna_today": today if isinstance(today, date) else timezone.localdate(),
        }
    )
    return context

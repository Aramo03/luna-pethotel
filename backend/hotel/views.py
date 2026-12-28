import json
from datetime import date

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.db import transaction
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import FAQ, Booking, ContactMessage, ExtraService, Review, Room

USD_TO_AMD = 390
PICKUP_SLUG = "pet-taxi"
SERVICE_SLUGS = {
    "comfortable-boarding",
    "daily-walks",
    "grooming-spa",
    "healthy-meals",
    "play-social-time",
    "veterinary-support",
}


def room_payload(room):
    return {
        "slug": room.slug,
        "name": room.name,
        "eyebrow": room.eyebrow,
        "summary": room.summary,
        "features": room.features,
        "price_usd": room.price_usd,
        "price_amd": room.price_usd * USD_TO_AMD,
        "photo": room.photo,
        "detail_intro": room.detail_intro,
        "is_popular": room.is_popular,
    }


@require_GET
def health(request):
    return JsonResponse({"ok": True})


@require_GET
def rooms(request):
    return JsonResponse({"rooms": [room_payload(room) for room in Room.objects.all()]})


@require_GET
def room_detail(request, slug):
    try:
        room = Room.objects.get(slug=slug)
    except Room.DoesNotExist:
        return JsonResponse({"error": "Room not found"}, status=404)
    return JsonResponse(room_payload(room))


@require_GET
def reviews(request):
    items = [
        {
            "owner_name": review.owner_name,
            "pet_label": review.pet_label,
            "quote": review.quote,
            "photo": review.photo,
            "is_featured": review.is_featured,
        }
        for review in Review.objects.all()
    ]
    return JsonResponse({"reviews": items})


@require_GET
def faqs(request):
    items = [{"question": faq.question, "answer": faq.answer} for faq in FAQ.objects.all()]
    return JsonResponse({"faqs": items})


@require_GET
def extras(request):
    items = [
        {"slug": extra.slug, "name": extra.name, "price_amd": extra.price_amd}
        for extra in ExtraService.objects.all()
    ]
    return JsonResponse({"extras": items, "usd_to_amd": USD_TO_AMD})


def parse_body(request):
    try:
        content_length = int(request.META.get("CONTENT_LENGTH") or 0)
    except (TypeError, ValueError):
        content_length = 0
    if content_length > 32_768:
        return None
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return data if isinstance(data, dict) else None


@csrf_exempt
@require_POST
def create_booking(request):
    data = parse_body(request)
    if data is None:
        return JsonResponse({"error": "Invalid or oversized JSON object"}, status=400)

    required = [
        "check_in",
        "check_out",
        "service",
        "owner_name",
        "phone",
        "email",
        "pet_name",
        "pet_type",
    ]
    missing = [field for field in required if not isinstance(data.get(field), str) or not data[field].strip()]
    if missing:
        return JsonResponse({"error": "Missing fields", "fields": missing}, status=400)

    pickup_requested = data.get("pickup_requested")
    if not isinstance(pickup_requested, bool):
        return JsonResponse({"error": "Choose Yes or No for hotel pickup.", "fields": ["pickup_requested"]}, status=400)

    try:
        check_in = date.fromisoformat(data["check_in"])
        check_out = date.fromisoformat(data["check_out"])
    except ValueError:
        return JsonResponse({"error": "Invalid dates"}, status=400)

    if check_in < date.today():
        return JsonResponse({"error": "Check-in cannot be in the past", "fields": ["check_in"]}, status=400)

    service = data["service"].strip()
    if service not in SERVICE_SLUGS:
        return JsonResponse({"error": "Invalid service"}, status=400)

    lengths = {"owner_name": 120, "phone": 40, "email": 254, "pet_name": 80, "pet_type": 40, "notes": 10_000}
    for field, limit in lengths.items():
        value = data.get(field, "")
        if not isinstance(value, str) or len(value.strip()) > limit:
            return JsonResponse({"error": f"Invalid {field}", "fields": [field]}, status=400)
    try:
        validate_email(data["email"].strip())
    except ValidationError:
        return JsonResponse({"error": "Invalid email", "fields": ["email"]}, status=400)

    nights = (check_out - check_in).days
    if nights < 1:
        return JsonResponse({"error": "Check-out must be after check-in"}, status=400)

    requested_extras = data.get("extras", [])
    if not isinstance(requested_extras, list) or any(not isinstance(slug, str) for slug in requested_extras):
        return JsonResponse({"error": "Invalid extras", "fields": ["extras"]}, status=400)
    extra_slugs = [slug for slug in requested_extras if slug != PICKUP_SLUG]
    if pickup_requested:
        extra_slugs.append(PICKUP_SLUG)
    extras = list(ExtraService.objects.filter(slug__in=extra_slugs))
    if set(extra_slugs) != {extra.slug for extra in extras}:
        return JsonResponse({"error": "One or more extra services are unavailable", "fields": ["extras"]}, status=400)
    if pickup_requested and not any(extra.slug == PICKUP_SLUG for extra in extras):
        return JsonResponse({"error": "Hotel pickup is currently unavailable."}, status=400)
    extras_total = sum(extra.price_amd for extra in extras)
    estimated_total = extras_total

    with transaction.atomic():
        booking = Booking.objects.create(
            check_in=check_in,
            check_out=check_out,
            service=service,
            owner_name=data["owner_name"].strip(),
            phone=data["phone"].strip(),
            email=data["email"].strip(),
            pet_name=data["pet_name"].strip(),
            pet_type=data["pet_type"].strip(),
            notes=(data.get("notes") or "").strip(),
            nights=nights,
            estimated_total_amd=estimated_total,
        )
        booking.extras.set(extras)

    return JsonResponse(
        {
            "id": booking.id,
            "nights": nights,
            "estimated_total_amd": estimated_total,
            "status": "preliminary",
        },
        status=201,
    )


@csrf_exempt
@require_POST
def create_contact(request):
    data = parse_body(request)
    if data is None:
        return JsonResponse({"error": "Invalid or oversized JSON object"}, status=400)

    if any(not isinstance(data.get(field), str) for field in ("name", "email", "message")):
        return JsonResponse({"error": "Name, email and message are required"}, status=400)
    name = data["name"].strip()
    email = data["email"].strip()
    message = data["message"].strip()
    if not name or not email or not message:
        return JsonResponse({"error": "Name, email and message are required"}, status=400)
    if len(name) > 120 or len(email) > 254 or len(message) > 10_000:
        return JsonResponse({"error": "One or more fields are too long"}, status=400)
    try:
        validate_email(email)
    except ValidationError:
        return JsonResponse({"error": "Invalid email", "fields": ["email"]}, status=400)

    ContactMessage.objects.create(name=name, email=email, message=message)
    return JsonResponse({"status": "received"}, status=201)

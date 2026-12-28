from django.core.management.base import BaseCommand

from hotel.models import Category, FAQ, ExtraService, Review, Room


class Command(BaseCommand):
    help = "Load Luna Pet Hotel starter content"

    def add_arguments(self, parser):
        parser.add_argument(
            "--if-empty",
            action="store_true",
            help="Skip seeding when rooms already exist.",
        )

    def handle(self, *args, **options):
        categories = [
            ("Pet Food", "pet-food", "Everyday and specialist food for dogs and cats."),
            ("Treats & Snacks", "treats-snacks", "Thoughtful rewards and tasty little treats."),
            ("Toys & Entertainment", "toys-entertainment", "Playful ways to keep curious pets engaged."),
            ("Beds & Comfort", "beds-comfort", "Soft spaces for rest and relaxation."),
            ("Collars & Accessories", "collars-accessories", "Useful everyday accessories for pets."),
            ("Grooming & Hygiene", "grooming-hygiene", "Care essentials for a clean, comfortable coat."),
            ("Travel Accessories", "travel-accessories", "Practical essentials for journeys with pets."),
            ("Special Pet Packages", "special-pet-packages", "Curated bundles for thoughtful pet care."),
        ]
        for name, slug, description in categories:
            Category.objects.get_or_create(slug=slug, defaults={"name": name, "description": description})

        if options["if_empty"] and Room.objects.exists():
            self.stdout.write("Luna content already present.")
            return

        rooms = [
            {
                "slug": "cozy-room",
                "name": "Cozy Room",
                "eyebrow": "THE LUNA COLLECTION",
                "summary": "A calm, warm corner for small and medium-sized pets.",
                "features": "Soft bed · 2 daily walks · Video monitoring",
                "price_usd": 32,
                "photo": "/assets/photos/cat-room.png",
                "detail_intro": "A quiet, comfortable room with a soft bed and room to settle at their own pace.",
                "is_popular": False,
                "sort_order": 1,
            },
            {
                "slug": "deluxe-suite",
                "name": "Deluxe Suite",
                "eyebrow": "THE LUNA COLLECTION",
                "summary": "More space, private playtime and a little extra attention.",
                "features": "Large lounge area · 3 daily walks · Daily photo update",
                "price_usd": 48,
                "photo": "/assets/photos/dogs-playing.png",
                "detail_intro": "A brighter suite with extra lounge space, private playtime and daily photo updates.",
                "is_popular": False,
                "sort_order": 2,
            },
            {
                "slug": "luna-vip-suite",
                "name": "Luna VIP Suite",
                "eyebrow": "MOST POPULAR",
                "summary": "Our most luxurious suite with exclusive care and maximum freedom.",
                "features": "Private playroom · Personal carer · Video calls",
                "price_usd": 68,
                "photo": "/assets/photos/vip-suite.png",
                "detail_intro": "Our most spacious retreat pairs a private, cozy room with attentive care and a daily routine shaped around your pet.",
                "is_popular": True,
                "sort_order": 3,
            },
        ]
        for item in rooms:
            Room.objects.update_or_create(slug=item["slug"], defaults=item)

        reviews = [
            {
                "owner_name": "Anna Sargsyan",
                "pet_label": "Bonnie’s owner",
                "quote": "Bonnie felt at home from day one. I received photos every day, and the team was incredibly thoughtful.",
                "photo": "/assets/photos/owner-anna.png",
                "is_featured": True,
                "sort_order": 1,
            },
            {
                "owner_name": "David Mkrtchyan",
                "pet_label": "Max’s owner",
                "quote": "Max came home happy and relaxed. The rooms are spotless and the team’s care feels completely genuine.",
                "photo": "/assets/photos/owner-david.png",
                "is_featured": False,
                "sort_order": 2,
            },
            {
                "owner_name": "Maria Petrosyan",
                "pet_label": "Lucy’s owner",
                "quote": "We finally found a place where we can leave Lucy with peace of mind. Luna truly is her second home.",
                "photo": "/assets/photos/owner-maria.png",
                "is_featured": False,
                "sort_order": 3,
            },
        ]
        Review.objects.all().delete()
        for item in reviews:
            Review.objects.create(**item)

        faqs = [
            (
                "Which vaccinations are required?",
                "Guests need age-appropriate core vaccinations, including rabies, plus current parasite prevention. Please bring your pet’s passport at check-in.",
            ),
            (
                "Can I bring my pet’s usual food?",
                "Yes. Bring labeled portions of their usual food and tell us about feeding times, amounts or sensitivities.",
            ),
            (
                "How will I know how their day is going?",
                "You receive daily photo updates, and the team can share how meals, walks and rest went.",
            ),
            (
                "What should I bring to the hotel?",
                "Bring their passport, usual food, any medication, and a familiar blanket or toy if it helps them settle.",
            ),
            (
                "Can I change or cancel a booking?",
                "Yes. Free changes or cancellation are available at least 48 hours before check-in.",
            ),
            (
                "Is someone there during the night?",
                "Yes. Luna is open 24/7, with care and supervision through the night.",
            ),
        ]
        FAQ.objects.all().delete()
        for index, (question, answer) in enumerate(faqs, start=1):
            FAQ.objects.create(question=question, answer=answer, sort_order=index)

        extras = [
            ("grooming-spa", "Grooming & Spa", 7000),
            ("private-walk", "Private walk", 4000),
            ("pet-taxi", "Hotel pickup", 1000),
        ]
        for slug, name, price in extras:
            ExtraService.objects.update_or_create(
                slug=slug, defaults={"name": name, "price_amd": price}
            )

        self.stdout.write(self.style.SUCCESS("Luna content is ready."))

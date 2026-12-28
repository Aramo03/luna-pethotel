from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _


class Room(models.Model):
    slug = models.SlugField(_("Slug"), unique=True)
    name = models.CharField(_("Name"), max_length=120)
    eyebrow = models.CharField(_("Eyebrow"), max_length=80)
    summary = models.TextField(_("Summary"))
    features = models.CharField(_("Features"), max_length=200)
    price_usd = models.PositiveIntegerField(_("Price USD"))
    photo = models.CharField(_("Photo"), max_length=200)
    detail_intro = models.TextField(_("Detail intro"))
    is_popular = models.BooleanField(_("Popular"), default=False)
    sort_order = models.PositiveSmallIntegerField(_("Sort order"), default=0)

    class Meta:
        ordering = ["sort_order"]
        verbose_name = _("Room")
        verbose_name_plural = _("Rooms")

    def __str__(self):
        return self.name


class Review(models.Model):
    owner_name = models.CharField(_("Owner name"), max_length=120)
    pet_label = models.CharField(_("Pet label"), max_length=120)
    quote = models.TextField(_("Quote"))
    photo = models.CharField(_("Photo"), max_length=200, blank=True)
    is_featured = models.BooleanField(_("Featured"), default=False)
    sort_order = models.PositiveSmallIntegerField(_("Sort order"), default=0)

    class Meta:
        ordering = ["sort_order"]
        verbose_name = _("Review")
        verbose_name_plural = _("Reviews")

    def __str__(self):
        return self.owner_name


class FAQ(models.Model):
    question = models.CharField(_("Question"), max_length=240)
    answer = models.TextField(_("Answer"))
    sort_order = models.PositiveSmallIntegerField(_("Sort order"), default=0)

    class Meta:
        ordering = ["sort_order"]
        verbose_name = _("FAQ")
        verbose_name_plural = _("FAQs")

    def __str__(self):
        return self.question


class ExtraService(models.Model):
    slug = models.SlugField(_("Slug"), unique=True)
    name = models.CharField(_("Name"), max_length=120)
    price_amd = models.PositiveIntegerField(_("Price AMD"))

    class Meta:
        verbose_name = _("Extra service")
        verbose_name_plural = _("Extra services")

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(_("Name"), max_length=120)
    slug = models.SlugField(_("Slug"), unique=True)
    description = models.TextField(_("Description"), blank=True)
    image = models.ImageField(_("Image"), upload_to="shop/categories/", blank=True)
    is_active = models.BooleanField(_("Active"), default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = _("Shop category")
        verbose_name_plural = _("Shop categories")

    def __str__(self):
        return self.name


class Product(models.Model):
    class SuitableFor(models.TextChoices):
        DOG = "dog", _("Dog")
        CAT = "cat", _("Cat")
        BOTH = "both", _("Dog and cat")

    name = models.CharField(_("Name"), max_length=160)
    slug = models.SlugField(_("Slug"), unique=True)
    description = models.TextField(_("Description"))
    short_description = models.CharField(_("Short description"), max_length=240)
    price = models.DecimalField(
        _("Price (AMD)"), max_digits=10, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    discount_price = models.DecimalField(
        _("Discount price (AMD)"), max_digits=10, decimal_places=2,
        blank=True, null=True, validators=[MinValueValidator(Decimal("0.01"))],
    )
    image = models.ImageField(_("Main image"), upload_to="shop/products/%Y/%m/", blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products", verbose_name=_("Category")
    )
    suitable_for = models.CharField(
        _("Suitable for"), max_length=8, choices=SuitableFor.choices, default=SuitableFor.BOTH
    )
    rating = models.DecimalField(
        _("Displayed rating"), max_digits=2, decimal_places=1, default=Decimal("0.0"),
        validators=[MinValueValidator(Decimal("0.0")), MaxValueValidator(Decimal("5.0"))],
        help_text=_("Set the displayed rating manually. Do not enter fabricated customer reviews."),
    )
    stock_quantity = models.PositiveIntegerField(_("Stock quantity"), default=0)
    is_available = models.BooleanField(_("Published and available"), default=False)
    is_featured = models.BooleanField(_("Featured"), default=False)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)

    class Meta:
        ordering = ["-is_featured", "-created_at"]
        verbose_name = _("Product")
        verbose_name_plural = _("Products")

    def clean(self):
        super().clean()
        if self.discount_price is not None and self.price is not None and self.discount_price >= self.price:
            raise ValidationError({"discount_price": _("Discount price must be lower than the regular price.")})

    @property
    def effective_price(self):
        return self.discount_price if self.discount_price is not None else self.price

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="additional_images")
    image = models.ImageField(_("Image"), upload_to="shop/products/%Y/%m/")
    alt_text = models.CharField(_("Alternative text"), max_length=180, blank=True)
    sort_order = models.PositiveSmallIntegerField(_("Sort order"), default=0)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = _("Additional product image")
        verbose_name_plural = _("Additional product images")

    def __str__(self):
        return f"{self.product.name} image {self.pk or ''}".strip()


class AssistantKnowledge(models.Model):
    class Category(models.TextChoices):
        HOTEL = "hotel", _("Hotel information")
        ROOM = "room", _("Accommodation")
        SERVICE = "service", _("Services")
        PRICE = "price", _("Pricing")
        HOURS = "hours", _("Opening hours")
        LOCATION = "location", _("Location and directions")
        BOOKING = "booking", _("Booking")
        REQUIREMENTS = "requirements", _("Pet requirements")
        POLICY = "policy", _("Policies")
        FACILITY = "facility", _("Facilities")
        OTHER = "other", _("Other")

    title = models.CharField(_("Title"), max_length=180)
    category = models.CharField(_("Category"), max_length=20, choices=Category.choices, default=Category.OTHER)
    content = models.TextField(_("Confirmed information"))
    is_active = models.BooleanField(_("Active"), default=True)
    updated_at = models.DateTimeField(_("Updated at"), auto_now=True)
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)

    class Meta:
        ordering = ("category", "title")
        verbose_name = _("AI knowledge entry")
        verbose_name_plural = _("AI knowledge base")

    def __str__(self):
        return self.title


class Booking(models.Model):
    check_in = models.DateField(_("Check-in"))
    check_out = models.DateField(_("Check-out"))
    room = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        verbose_name=_("Room"),
    )
    service = models.CharField(_("Service"), max_length=80, blank=True)
    owner_name = models.CharField(_("Owner name"), max_length=120)
    phone = models.CharField(_("Phone"), max_length=40)
    email = models.EmailField(_("Email"))
    pet_name = models.CharField(_("Pet name"), max_length=80)
    pet_type = models.CharField(_("Pet type"), max_length=40)
    extras = models.ManyToManyField(ExtraService, blank=True, verbose_name=_("Extras"))
    notes = models.TextField(_("Notes"), blank=True)
    nights = models.PositiveIntegerField(_("Nights"))
    estimated_total_amd = models.PositiveIntegerField(_("Estimated total AMD"))
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)

    class Meta:
        verbose_name = _("Booking")
        verbose_name_plural = _("Bookings")

    def __str__(self):
        return f"{self.owner_name} · {self.pet_name}"


class ContactMessage(models.Model):
    name = models.CharField(_("Name"), max_length=120)
    email = models.EmailField(_("Email"))
    message = models.TextField(_("Message"))
    created_at = models.DateTimeField(_("Created at"), auto_now_add=True)

    class Meta:
        verbose_name = _("Message")
        verbose_name_plural = _("Messages")

    def __str__(self):
        return self.email

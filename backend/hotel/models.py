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

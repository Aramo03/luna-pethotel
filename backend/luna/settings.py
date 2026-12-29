import os
from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name, default):
    raw = os.environ.get(name)
    if not raw:
        return list(default)
    return [item.strip() for item in raw.split(",") if item.strip()]


SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "django-insecure-luna-pet-hotel-dev-key")
DEBUG = env_bool("DJANGO_DEBUG", True)
if not DEBUG and (
    not SECRET_KEY
    or SECRET_KEY.startswith("django-insecure-")
    or SECRET_KEY.startswith("replace-with-")
    or SECRET_KEY in {"change-me", "changeme"}
    or len(SECRET_KEY) < 50
):
    raise RuntimeError("DJANGO_SECRET_KEY must be a unique, randomly generated value of at least 50 characters when DJANGO_DEBUG=0.")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", ["127.0.0.1", "localhost"])
LUNA_SITE_URL = os.environ.get("LUNA_SITE_URL", "http://localhost:5173").rstrip("/")

INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    "hotel",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "luna.middleware.DefaultEnglishMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "luna.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "luna.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": Path(os.environ.get("DJANGO_DB_PATH", BASE_DIR / "db.sqlite3")),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Yerevan"
USE_I18N = True
USE_TZ = True
LANGUAGES = [
    ("en", _("English")),
    ("ru", _("Russian")),
    ("hy", _("Armenian")),
]
LOCALE_PATHS = [BASE_DIR / "locale"]

LOGIN_REDIRECT_URL = "/admin/"
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("DJANGO_MEDIA_ROOT", BASE_DIR / "media"))
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_THROTTLE_RATES": {"assistant_chat": os.environ.get("ASSISTANT_CHAT_RATE", "12/minute")},
}

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

CORS_ALLOWED_ORIGINS = env_list(
    "DJANGO_CORS_ALLOWED_ORIGINS",
    [
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
)
CSRF_TRUSTED_ORIGINS = env_list(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    [
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:8001",
        "http://localhost:8001",
    ],
)

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
USE_X_FORWARDED_HOST = True
if not DEBUG:
    SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", "31536000"))
    SESSION_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    CSRF_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    # Nginx redirects HTTP and forwards X-Forwarded-Proto for HTTPS requests.
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    SECURE_REDIRECT_EXEMPT = [r"^api/health/?$"]

UNFOLD = {
    "SITE_TITLE": "Luna Admin",
    "SITE_HEADER": "Luna Pet Hotel",
    "SITE_SUBHEADER": _("Care desk"),
    "SITE_SYMBOL": "pets",
    "SITE_URL": f"{LUNA_SITE_URL}/",
    "SITE_ICON": lambda request: static("img/luna-mark.svg"),
    "SITE_LOGO": lambda request: static("img/luna-mark.svg"),
    "SITE_FAVICONS": [
        {
            "rel": "icon",
            "sizes": "32x32",
            "type": "image/svg+xml",
            "href": lambda request: static("img/luna-mark.svg"),
        },
    ],
    "SITE_DROPDOWN": [
        {
            "icon": "language",
            "title": _("Open website"),
            "link": f"{LUNA_SITE_URL}/",
        },
        {
            "icon": "calendar_month",
            "title": _("Booking page"),
            "link": f"{LUNA_SITE_URL}/booking",
        },
    ],
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": False,
    "SHOW_BACK_BUTTON": True,
    "SHOW_LANGUAGES": True,
    "LANGUAGE_FLAGS": {},
    "DASHBOARD_CALLBACK": "hotel.dashboard.dashboard_callback",
    "ENVIRONMENT": "hotel.dashboard.environment_callback",
    "LOGIN": {
        "image": lambda request: static("img/login-cocker.png"),
        "redirect_after": lambda request: reverse_lazy("admin:index"),
    },
    "STYLES": [
        lambda request: static("css/luna-admin.css"),
    ],
    "BORDER_RADIUS": "12px",
    "COLORS": {
        "base": {
            "50": "oklch(100% 0 0)",
            "100": "oklch(94.3% 0.035 57.6)",
            "200": "oklch(88.6% 0.070 54.8)",
            "300": "oklch(83.4% 0.106 54.6)",
            "400": "oklch(78.4% 0.142 52.7)",
            "500": "oklch(62.4% 0.143 51.2)",
            "600": "oklch(52.0% 0.128 51.0)",
            "700": "oklch(42.0% 0.108 50.8)",
            "800": "oklch(32.0% 0.078 50.4)",
            "900": "oklch(24.0% 0.052 50.0)",
            "950": "oklch(18.0% 0.034 49.5)",
        },
        "primary": {
            "50": "oklch(97.4% 0.016 58.6)",
            "100": "oklch(94.3% 0.035 57.6)",
            "200": "oklch(88.6% 0.070 54.8)",
            "300": "oklch(83.4% 0.106 54.6)",
            "400": "oklch(78.4% 0.142 52.7)",
            "500": "oklch(71.8% 0.143 53.1)",
            "600": "oklch(62.4% 0.143 51.2)",
            "700": "oklch(52.0% 0.128 51.0)",
            "800": "oklch(42.0% 0.108 50.8)",
            "900": "oklch(32.0% 0.078 50.4)",
            "950": "oklch(24.0% 0.052 50.0)",
        },
        "font": {
            "subtle-light": "var(--color-base-500)",
            "subtle-dark": "var(--color-base-300)",
            "default-light": "var(--color-base-800)",
            "default-dark": "var(--color-base-100)",
            "important-light": "var(--color-base-950)",
            "important-dark": "var(--color-base-50)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": _("Overview"),
                "separator": True,
                "items": [
                    {
                        "title": _("Dashboard"),
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                ],
            },
            {
                "title": _("Hotel"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Bookings"),
                        "icon": "calendar_month",
                        "link": reverse_lazy("admin:hotel_booking_changelist"),
                        "badge": "hotel.dashboard.bookings_badge",
                        "badge_variant": "primary",
                    },
                    {
                        "title": _("Messages"),
                        "icon": "mail",
                        "link": reverse_lazy("admin:hotel_contactmessage_changelist"),
                        "badge": "hotel.dashboard.messages_badge",
                    },
                    {
                        "title": _("Rooms"),
                        "icon": "cottage",
                        "link": reverse_lazy("admin:hotel_room_changelist"),
                    },
                    {
                        "title": _("Extra services"),
                        "icon": "spa",
                        "link": reverse_lazy("admin:hotel_extraservice_changelist"),
                    },
                ],
            },
            {
                "title": _("Shop"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Products"),
                        "icon": "inventory_2",
                        "link": reverse_lazy("admin:hotel_product_changelist"),
                    },
                    {
                        "title": _("Categories"),
                        "icon": "category",
                        "link": reverse_lazy("admin:hotel_category_changelist"),
                    },
                ],
            },
            {
                "title": _("Content"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Reviews"),
                        "icon": "reviews",
                        "link": reverse_lazy("admin:hotel_review_changelist"),
                    },
                    {
                        "title": _("FAQs"),
                        "icon": "help",
                        "link": reverse_lazy("admin:hotel_faq_changelist"),
                    },
                    {
                        "title": _("AI knowledge base"),
                        "icon": "smart_toy",
                        "link": reverse_lazy("admin:hotel_assistantknowledge_changelist"),
                    },
                ],
            },
            {
                "title": _("Access"),
                "separator": True,
                "collapsible": True,
                "items": [
                    {
                        "title": _("Users"),
                        "icon": "person",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                    },
                    {
                        "title": _("Groups"),
                        "icon": "group",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                ],
            },
        ],
    },
}

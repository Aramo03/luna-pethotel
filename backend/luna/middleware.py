from django.conf import settings
from django.utils import translation


class DefaultEnglishMiddleware:
    """Use English until the admin language switcher sets a cookie."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        allowed = {code for code, _name in settings.LANGUAGES}
        chosen = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
        if chosen not in allowed:
            translation.activate("en")
            request.LANGUAGE_CODE = "en"
        response = self.get_response(request)
        response.headers["Content-Language"] = translation.get_language() or "en"
        return response

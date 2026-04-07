from django.utils.deprecation import MiddlewareMixin
from django.utils import timezone
from .models import Session


class CustomSessionMiddleware(MiddlewareMixin):
    """Middleware для установки request.user и request.session_obj
    на основе cookie 'sessionid'.
    """

    def process_request(self, request):
        """Читает cookie, находит сессию и привязывает активного пользователя к request.

        Если сессия не найдена или пользователь неактивен – request.user = None.
        """

        session_key = request.COOKIES.get("sessionid")
        if session_key:
            try:
                session = Session.objects.select_related("user").get(
                    session_key=session_key, expires_at__gt=timezone.now()
                )
                if session.user.is_active:
                    request.user = session.user
                    request.session_obj = session
                    return
            except Session.DoesNotExist:
                pass
        request.user = None
        request.session_obj = None

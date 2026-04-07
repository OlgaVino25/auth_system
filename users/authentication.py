from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.utils import timezone
from .models import Session


class CustomSessionAuthentication(BaseAuthentication):
    """DRF аутентификация через сессионную cookie 'sessionid'.

    Если cookie валидна и пользователь активен, возвращает (user, None).
    Иначе – None или AuthenticationFailed.
    """

    def authenticate(self, request):
        """Извлекает сессию из cookie и возвращает пользователя.

        Args:
            request (Request): HTTP-запрос.

        Returns:
            tuple: (user, None) если аутентификация успешна.

        Raises:
            AuthenticationFailed: Если сессия не найдена, истекла или пользователь неактивен.
        """

        session_key = request.COOKIES.get("sessionid")
        if not session_key:
            return None
        try:
            session = Session.objects.select_related("user").get(
                session_key=session_key, expires_at__gt=timezone.now()
            )
            if not session.user.is_active:
                raise AuthenticationFailed("Учётная запись деактивирована")
            return (session.user, None)
        except Session.DoesNotExist:
            raise AuthenticationFailed("Неверная или просроченная сессия")

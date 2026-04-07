from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import BasePermission, AllowAny
from rest_framework.exceptions import AuthenticationFailed
from .models import User, Session
from access.models import Role
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserUpdateSerializer,
)

from auth_system.constants import SESSION_LIFETIME_DAYS


SESSION_COOKIE_MAX_AGE = SESSION_LIFETIME_DAYS * 24 * 60 * 60


def _set_session_cookie(response, session_key):
    response.set_cookie(
        key="sessionid",
        value=session_key,
        httponly=True,
        max_age=SESSION_COOKIE_MAX_AGE,
        samesite="Lax",
    )


def _delete_session_cookie(response):
    response.delete_cookie("sessionid")


class IsCustomAuthenticated(BasePermission):
    """Проверяет, что пользователь аутентифицирован и активен (is_active=True)."""

    def has_permission(self, request, view):
        return (
            request.user is not None
            and hasattr(request.user, "id")
            and request.user.is_active
        )


class TestAuthView(APIView):
    """Тестовый эндпоинт, возвращающий данные аутентифицированного пользователя."""

    permission_classes = [IsCustomAuthenticated]

    def get(self, request):
        return Response(
            {
                "user_id": request.user.id,
                "email": request.user.email,
                "name": f"{request.user.first_name} {request.user.last_name}",
            }
        )


class RegisterView(APIView):
    """Регистрация нового пользователя (доступно всем)."""

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        try:
            user_role = Role.objects.get(name="user")
            user.role = user_role
            user.save()
        except Role.DoesNotExist:
            pass

        return Response(
            {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "message": "Регистрация успешна",
            },
            status=201,
        )


class LoginView(APIView):
    """Логин: проверка email/пароля, создание сессии, установка cookie."""

    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            raise AuthenticationFailed("Необходимо указать email и пароль")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise AuthenticationFailed("Неверный email или пароль")

        if not user.is_active:
            raise AuthenticationFailed("Учётная запись деактивирована")

        if not user.check_password(password):
            raise AuthenticationFailed("Неверный email или пароль")

        session = Session.objects.create(user=user)

        response = Response(
            {"message": "Вход выполнен", "user_id": user.id, "email": user.email}
        )
        _set_session_cookie(response, session.session_key)
        return response


class LogoutView(APIView):
    """Логаут: удаление текущей сессии и cookie."""

    permission_classes = [IsCustomAuthenticated]

    def post(self, request):
        if request.session_obj:
            request.session_obj.delete()
        response = Response({"message": "Выход выполнен"})
        _delete_session_cookie(response)
        return response


class ProfileView(APIView):
    """Просмотр и обновление профиля (только для аутентифицированных)."""

    permission_classes = [IsCustomAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response(serializer.data)

    def patch(self, request):
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserProfileSerializer(request.user).data)


class DeleteAccountView(APIView):
    """Мягкое удаление аккаунта: is_active=False, удаление всех сессий, логаут."""

    permission_classes = [IsCustomAuthenticated]

    def post(self, request):
        user = request.user
        user.is_active = False
        user.save()
        Session.objects.filter(user=user).delete()
        response = Response({"message": "Аккаунт деактивирован"})
        _delete_session_cookie(response)
        return response

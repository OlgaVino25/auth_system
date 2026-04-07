import bcrypt
import secrets

from django.db import models
from django.utils import timezone
from auth_system.constants import SESSION_LIFETIME_DAYS


class User(models.Model):
    """Модель пользователя с ручным управлением паролями (bcrypt).

    Attributes:
        email (EmailField): Уникальный email пользователя (используется для входа).
        first_name (CharField): Имя.
        last_name (CharField): Фамилия.
        patronymic (CharField): Отчество (необязательное).
        password_hash (CharField): Хеш пароля (bcrypt).
        is_active (BooleanField): Флаг активности (мягкое удаление).
        created_at (DateTimeField): Дата создания.
        updated_at (DateTimeField): Дата последнего обновления.
        role (ForeignKey): Роль пользователя (из приложения access).
    """

    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    patronymic = models.CharField(
        max_length=50, blank=True, null=True, verbose_name="Отчество"
    )
    password_hash = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    role = models.ForeignKey(
        "access.Role",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_username(self):
        return self.email

    def get_full_name(self):
        return f"{self.last_name} {self.first_name}"

    def get_short_name(self):
        return self.first_name

    def set_password(self, raw_password):
        """Устанавливает хеш пароля.

        Args:
            raw_password (str): Пароль в открытом виде.

        Returns:
            None
        """

        salt = bcrypt.gensalt()
        self.password_hash = bcrypt.hashpw(raw_password.encode("utf-8"), salt).decode(
            "utf-8"
        )

    def check_password(self, raw_password):
        """Проверяет соответствие пароля хешу.

        Args:
            raw_password (str): Пароль для проверки.

        Returns:
            bool: True, если пароль верен, иначе False.
        """

        return bcrypt.checkpw(
            raw_password.encode("utf-8"), self.password_hash.encode("utf-8")
        )

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.email})"

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


class Session(models.Model):
    """Модель сессии для аутентификации.

    Attributes:
        user (ForeignKey): Пользователь, которому принадлежит сессия.
        session_key (CharField): Уникальный ключ сессии (токен).
        created_at (DateTimeField): Дата создания сессии.
        expires_at (DateTimeField): Дата истечения сессии.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    session_key = models.CharField(max_length=64, unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    def save(self, *args, **kwargs):
        """Генерирует session_key и expires_at, если они не заданы."""

        if not self.session_key:
            self.session_key = secrets.token_urlsafe(32)
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(
                days=SESSION_LIFETIME_DAYS
            )
        super().save(*args, **kwargs)

    def is_valid(self):
        """Проверяет, не истекла ли сессия."""

        return timezone.now() < self.expires_at

    def __str__(self):
        return f"Сессия {self.user.email} до {self.expires_at}"

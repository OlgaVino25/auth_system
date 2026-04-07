from rest_framework import serializers
from .models import User
from auth_system.constants import MIN_PASSWORD_LENGTH


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации пользователя.

    Поля:
        password (CharField): Пароль (только запись).
        confirm_password (CharField): Подтверждение пароля (только запись).
    """

    password = serializers.CharField(write_only=True, min_length=MIN_PASSWORD_LENGTH)
    confirm_password = serializers.CharField(
        write_only=True, min_length=MIN_PASSWORD_LENGTH
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "patronymic",
            "password",
            "confirm_password",
        ]

    def validate(self, data):
        """Проверяет совпадение пароля и подтверждения.

        Args:
            data (dict): Данные для валидации.

        Raises:
            ValidationError: Если пароли не совпадают.

        Returns:
            dict: Валидированные данные.
        """

        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Пароли не совпадают"}
            )
        return data

    def create(self, validated_data):
        """Создаёт пользователя с хешированным паролем.

        Args:
            validated_data (dict): Валидированные данные (без confirm_password).

        Returns:
            User: Созданный пользователь.
        """

        validated_data.pop("confirm_password")
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Сериализатор для просмотра профиля (только чтение для некоторых полей)."""

    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "patronymic", "is_active"]
        read_only_fields = ["id", "email", "is_active"]


class UserUpdateSerializer(serializers.ModelSerializer):
    """Сериализатор для обновления имени, фамилии, отчества."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "patronymic"]

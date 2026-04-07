from rest_framework import serializers
from .models import Role, BusinessElement, AccessRolesRules


class RoleSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Role."""

    class Meta:
        model = Role
        fields = "__all__"


class BusinessElementSerializer(serializers.ModelSerializer):
    """Сериализатор для модели BusinessElement."""

    class Meta:
        model = BusinessElement
        fields = "__all__"


class AccessRolesRulesSerializer(serializers.ModelSerializer):
    """Сериализатор для модели AccessRolesRules с дополнительными полями role_name, element_name."""

    role_name = serializers.CharField(source="role.name", read_only=True)
    element_name = serializers.CharField(source="element.name", read_only=True)

    class Meta:
        model = AccessRolesRules
        fields = "__all__"

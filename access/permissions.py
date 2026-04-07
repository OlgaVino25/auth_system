from rest_framework.permissions import BasePermission
from access.models import AccessRolesRules


def AccessPermissionFactory(element_name, action):
    """Фабрика, создающая класс разрешения для указанного элемента и действия.

    Args:
        element_name (str): Имя бизнес-элемента (например, 'items').
        action (str): Действие ('read', 'read_all', 'create', 'update', 'update_all',
                      'delete', 'delete_all').

    Returns:
        class: Класс разрешения, наследуемый от BasePermission.
    """

    class AccessPermission(BasePermission):
        def has_permission(self, request, view):
            if not request.user or not request.user.is_authenticated:
                return False
            user = request.user
            if not user.role:
                return False
            try:
                rule = AccessRolesRules.objects.get(
                    role=user.role, element__name=element_name
                )
            except AccessRolesRules.DoesNotExist:
                return False

            action_field_map = {
                "read": "read_permission",
                "read_all": "read_all_permission",
                "create": "create_permission",
                "update": "update_permission",
                "update_all": "update_all_permission",
                "delete": "delete_permission",
                "delete_all": "delete_all_permission",
            }
            field = action_field_map.get(action)
            if not field:
                return False

            if action in ("read", "update", "delete"):
                all_field = action + "_all_permission"
                if getattr(rule, all_field, False):
                    return True

            return getattr(rule, field, False)

        def has_object_permission(self, request, view, obj):
            try:
                rule = AccessRolesRules.objects.get(
                    role=request.user.role, element__name=element_name
                )
            except AccessRolesRules.DoesNotExist:
                return False

            all_flag_map = {
                "read": "read_all_permission",
                "update": "update_all_permission",
                "delete": "delete_all_permission",
            }
            all_flag = all_flag_map.get(action)
            if all_flag and getattr(rule, all_flag, False):
                return True

            if action in ("read", "update", "delete") and hasattr(obj, "owner"):
                return obj.owner == request.user

            return True

    return AccessPermission

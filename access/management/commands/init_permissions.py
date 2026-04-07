from django.core.management.base import BaseCommand
from access.models import Role, BusinessElement, AccessRolesRules
from users.models import User


class Command(BaseCommand):
    """Управляющая команда для инициализации ролей и правил доступа.

    Создаёт роли admin, user, guest; бизнес-элементы users, items, access_rules;
    назначает соответствующие права. Всем существующим пользователям без роли
    присваивает роль 'user'.
    """

    help = "Инициализация ролей и правил доступа"

    def handle(self, *args, **options):
        admin_role, _ = Role.objects.get_or_create(
            name="admin", defaults={"description": "Администратор"}
        )
        user_role, _ = Role.objects.get_or_create(
            name="user", defaults={"description": "Обычный пользователь"}
        )
        guest_role, _ = Role.objects.get_or_create(
            name="guest", defaults={"description": "Гость"}
        )

        users_elem, _ = BusinessElement.objects.get_or_create(
            name="users", defaults={"description": "Пользователи"}
        )
        items_elem, _ = BusinessElement.objects.get_or_create(
            name="items", defaults={"description": "Тестовые объекты"}
        )
        rules_elem, _ = BusinessElement.objects.get_or_create(
            name="access_rules", defaults={"description": "Правила доступа"}
        )

        for elem in [users_elem, items_elem, rules_elem]:
            AccessRolesRules.objects.update_or_create(
                role=admin_role,
                element=elem,
                defaults={
                    "read_permission": True,
                    "read_all_permission": True,
                    "create_permission": True,
                    "update_permission": True,
                    "update_all_permission": True,
                    "delete_permission": True,
                    "delete_all_permission": True,
                },
            )

        AccessRolesRules.objects.update_or_create(
            role=user_role,
            element=users_elem,
            defaults={
                "read_permission": True,
                "read_all_permission": False,
                "create_permission": False,
                "update_permission": True,
                "update_all_permission": False,
                "delete_permission": True,
                "delete_all_permission": False,
            },
        )
        AccessRolesRules.objects.update_or_create(
            role=user_role,
            element=items_elem,
            defaults={
                "read_permission": True,
                "read_all_permission": False,
                "create_permission": True,
                "update_permission": True,
                "update_all_permission": False,
                "delete_permission": True,
                "delete_all_permission": False,
            },
        )

        AccessRolesRules.objects.update_or_create(
            role=guest_role,
            element=items_elem,
            defaults={
                "read_permission": False,
                "read_all_permission": True,
                "create_permission": False,
                "update_permission": False,
                "update_all_permission": False,
                "delete_permission": False,
                "delete_all_permission": False,
            },
        )

        for user in User.objects.all():
            if not user.role:
                user.role = user_role
                user.save()

        self.stdout.write(self.style.SUCCESS("Роли и правила успешно инициализированы"))

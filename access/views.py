from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import BasePermission
from .models import Role, BusinessElement, AccessRolesRules, MockItem
from .serializers import (
    RoleSerializer,
    BusinessElementSerializer,
    AccessRolesRulesSerializer,
)
from access.permissions import AccessPermissionFactory


class IsAdminPermission(BasePermission):
    """Разрешение: доступ только для пользователей с ролью 'admin'.

    Проверяет, что пользователь аутентифицирован, имеет роль и её имя равно 'admin'.
    """

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role
            and request.user.role.name == "admin"
        )


class RoleListView(APIView):
    """Эндпоинт для просмотра и создания ролей.

    Доступен только администраторам.
    GET  – список всех ролей.
    POST – создание новой роли.
    """

    permission_classes = [IsAdminPermission]

    def get(self, request):
        """Возвращает список всех ролей."""

        roles = Role.objects.all()
        serializer = RoleSerializer(roles, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Создаёт новую роль."""

        serializer = RoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class BusinessElementListView(APIView):
    """Эндпоинт для просмотра и создания бизнес-элементов.

    Доступен только администраторам.
    GET  – список всех элементов.
    POST – создание нового элемента.
    """

    permission_classes = [IsAdminPermission]

    def get(self, request):
        """Возвращает список всех бизнес-элементов."""

        elements = BusinessElement.objects.all()
        serializer = BusinessElementSerializer(elements, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Создаёт новый бизнес-элемент."""

        serializer = BusinessElementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class AccessRuleListView(APIView):
    """Эндпоинт для просмотра и создания правил доступа.

    Доступен только администраторам.
    GET  – список всех правил с подгрузкой связанных ролей и элементов.
    POST – создание нового правила.
    """

    permission_classes = [IsAdminPermission]

    def get(self, request):
        """Возвращает список всех правил доступа."""

        rules = AccessRolesRules.objects.select_related("role", "element").all()
        serializer = AccessRolesRulesSerializer(rules, many=True)
        return Response(serializer.data)

    def post(self, request):
        """Создаёт новое правило доступа."""

        serializer = AccessRolesRulesSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class AccessRuleDetailView(APIView):
    """Эндпоинт для получения, обновления и удаления конкретного правила доступа.

    Доступен только администраторам.
    GET    – детали правила.
    PATCH  – частичное обновление.
    DELETE – удаление правила.
    """

    permission_classes = [IsAdminPermission]

    def get(self, request, pk):
        """Возвращает правило доступа по ID. Возвращает 404, если не найдено."""

        try:
            rule = AccessRolesRules.objects.select_related("role", "element").get(pk=pk)
        except AccessRolesRules.DoesNotExist:
            return Response(status=404)
        serializer = AccessRolesRulesSerializer(rule)
        return Response(serializer.data)

    def patch(self, request, pk):
        """Обновляет правило доступа по ID. Возвращает 404, если не найдено."""

        try:
            rule = AccessRolesRules.objects.select_related("role", "element").get(pk=pk)
        except AccessRolesRules.DoesNotExist:
            return Response(status=404)
        serializer = AccessRolesRulesSerializer(rule, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        """Удаляет правило доступа по ID. Возвращает 404, если не найдено."""

        try:
            rule = AccessRolesRules.objects.get(pk=pk)
        except AccessRolesRules.DoesNotExist:
            return Response(status=404)
        rule.delete()
        return Response(status=204)


class MockItemListView(APIView):
    """Эндпоинт для работы со списком тестовых объектов (MockItem).

    GET  – возвращает объекты, принадлежащие текущему пользователю.
    POST – создаёт новый объект от имени текущего пользователя.

    Права проверяются через фабрику AccessPermissionFactory:
    - для GET требуется read_permission на элемент 'items',
    - для POST требуется create_permission на элемент 'items'.
    """

    def get(self, request):
        """Возвращает список объектов текущего пользователя."""

        if not request.user or not request.user.is_authenticated:
            return Response({"detail": "Не авторизован"}, status=401)

        perm = AccessPermissionFactory("items", "read")()
        if not perm.has_permission(request, None):
            return Response({"error": "Forbidden"}, status=403)
        items = MockItem.objects.filter(owner=request.user)
        return Response(
            [{"id": i.id, "name": i.name, "owner_id": i.owner_id} for i in items]
        )

    def post(self, request):
        """Создаёт новый объект с указанным именем."""

        if not request.user or not request.user.is_authenticated:
            return Response({"detail": "Не авторизован"}, status=401)

        perm = AccessPermissionFactory("items", "create")()
        if not perm.has_permission(request, None):
            return Response({"error": "Forbidden"}, status=403)
        name = request.data.get("name")
        if not name:
            return Response({"error": "name is required"}, status=400)
        item = MockItem.objects.create(name=name, owner=request.user)
        return Response({"id": item.id, "name": item.name}, status=201)


class MockItemDetailView(APIView):
    """Эндпоинт для получения деталей тестового объекта.

    Доступ требует read_permission на элемент 'items' и,
    если объект имеет владельца, дополнительно проверяется,
    что владелец совпадает с текущим пользователем (через has_object_permission).
    """

    permission_classes = [AccessPermissionFactory("items", "read")]

    def get(self, request, pk):
        """Возвращает объект по ID с проверкой прав доступа."""

        if not request.user or not request.user.is_authenticated:
            return Response({"detail": "Не авторизован"}, status=401)

        try:
            item = MockItem.objects.get(pk=pk)
        except MockItem.DoesNotExist:
            return Response(status=404)
        self.check_object_permissions(request, item)
        return Response({"id": item.id, "name": item.name, "owner_id": item.owner_id})

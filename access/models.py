from django.db import models


class Role(models.Model):
    """Роль пользователя для системы разграничения доступа."""

    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Роль"
        verbose_name_plural = "Роли"


class BusinessElement(models.Model):
    """Объект бизнес-приложения (ресурс), к которому применяются правила доступа."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Объект бизнес-приложения"
        verbose_name_plural = "Объекты бизнес-приложения"


class AccessRolesRules(models.Model):
    """Правило доступа: связь роли и бизнес-элемента с набором флагов разрешений.

    Флаги:
        read_permission – чтение своих объектов
        read_all_permission – чтение всех объектов
        create_permission – создание
        update_permission – изменение своих объектов
        update_all_permission – изменение всех объектов
        delete_permission – удаление своих объектов
        delete_all_permission – удаление всех объектов
    """

    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="rules")
    element = models.ForeignKey(
        BusinessElement, on_delete=models.CASCADE, related_name="rules"
    )

    read_permission = models.BooleanField(default=False)
    read_all_permission = models.BooleanField(default=False)

    create_permission = models.BooleanField(default=False)

    update_permission = models.BooleanField(default=False)
    update_all_permission = models.BooleanField(default=False)

    delete_permission = models.BooleanField(default=False)
    delete_all_permission = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.role.name} -> {self.element.name}"

    class Meta:
        verbose_name = "Правило доступа"
        verbose_name_plural = "Правила доступа"
        unique_together = ("role", "element")


class MockItem(models.Model):
    """Тестовый объект для демонстрации работы системы прав (владелец – создатель)."""

    name = models.CharField(max_length=100)
    owner = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="items"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

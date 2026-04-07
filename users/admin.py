from django.contrib import admin
from .models import User, Session


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "email", "first_name", "last_name", "is_active", "created_at")
    list_filter = ("is_active", "role")
    search_fields = ("email", "first_name", "last_name")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("user", "session_key", "created_at", "expires_at")
    list_filter = ("created_at", "expires_at")
    search_fields = ("user__email", "session_key")

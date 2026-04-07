from django.urls import path
from users.views import (
    TestAuthView,
    RegisterView,
    LoginView,
    LogoutView,
    ProfileView,
    DeleteAccountView,
)
from access.views import (
    RoleListView,
    BusinessElementListView,
    AccessRuleListView,
    AccessRuleDetailView,
    MockItemListView,
    MockItemDetailView,
)


urlpatterns = [
    path("api/test-auth/", TestAuthView.as_view(), name="test_auth"),
    path("api/register/", RegisterView.as_view(), name="register"),
    path("api/login/", LoginView.as_view(), name="login"),
    path("api/logout/", LogoutView.as_view(), name="logout"),
    path("api/profile/", ProfileView.as_view(), name="profile"),
    path("api/delete-account/", DeleteAccountView.as_view(), name="delete_account"),
    path("api/admin/roles/", RoleListView.as_view(), name="admin_roles"),
    path(
        "api/admin/elements/", BusinessElementListView.as_view(), name="admin_elements"
    ),
    path("api/admin/rules/", AccessRuleListView.as_view(), name="admin_rules"),
    path(
        "api/admin/rules/<int:pk>/",
        AccessRuleDetailView.as_view(),
        name="admin_rule_detail",
    ),
    path("api/mock-items/", MockItemListView.as_view(), name="mock_items"),
    path(
        "api/mock-items/<int:pk>/",
        MockItemDetailView.as_view(),
        name="mock_item_detail",
    ),
]

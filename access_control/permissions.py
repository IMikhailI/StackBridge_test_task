from rest_framework.permissions import BasePermission


class IsAdministrator(BasePermission):
    message = "Administrator role is required"

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_superuser or request.user.user_roles.filter(role__code="admin").exists())
        )

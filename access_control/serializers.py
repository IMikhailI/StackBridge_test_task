from rest_framework import serializers
from .models import AccessRule, BusinessResource, Role, UserRole


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = "__all__"


class BusinessResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessResource
        fields = "__all__"


class AccessRuleSerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(source="role.code", read_only=True)
    resource_code = serializers.CharField(source="resource.code", read_only=True)

    class Meta:
        model = AccessRule
        fields = (
            "id", "role", "role_code", "resource", "resource_code",
            "can_read", "can_read_all", "can_create", "can_update",
            "can_update_all", "can_delete", "can_delete_all",
        )


class UserRoleSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    role_code = serializers.CharField(source="role.code", read_only=True)

    class Meta:
        model = UserRole
        fields = ("id", "user", "user_email", "role", "role_code")

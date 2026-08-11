from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "middle_name", "roles", "created_at")
        read_only_fields = ("id", "email", "roles", "created_at")

    def get_roles(self, obj):
        return list(obj.user_roles.values_list("role__code", flat=True))


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_repeat = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("email", "password", "password_repeat", "first_name", "last_name", "middle_name")

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_repeat"):
            raise serializers.ValidationError({"password_repeat": "Passwords do not match"})
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        from access_control.models import Role, UserRole
        role, _ = Role.objects.get_or_create(code="user", defaults={"name": "User"})
        UserRole.objects.create(user=user, role=role)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(email=attrs["email"], password=attrs["password"])
        if user is None:
            raise serializers.ValidationError("Invalid email or password")
        if not user.is_active:
            raise serializers.ValidationError("Account is inactive")
        attrs["user"] = user
        return attrs

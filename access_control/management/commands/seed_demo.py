from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from access_control.models import AccessRule, BusinessResource, Role, UserRole


class Command(BaseCommand):
    help = "Create idempotent demo users, roles, resources and access rules"

    def handle(self, *args, **options):
        User = get_user_model()
        roles = {}
        for code, name in (("admin", "Administrator"), ("manager", "Manager"), ("user", "User")):
            roles[code], _ = Role.objects.update_or_create(code=code, defaults={"name": name})

        documents, _ = BusinessResource.objects.update_or_create(
            code="documents", defaults={"name": "Documents", "description": "Mock business documents"}
        )
        permissions = {
            "admin": dict(can_read_all=True, can_create=True, can_update_all=True, can_delete_all=True),
            "manager": dict(can_read_all=True, can_create=True, can_update_all=True),
            "user": dict(can_read=True, can_create=True, can_update=True, can_delete=True),
        }
        for code, values in permissions.items():
            defaults = {field: False for field in (
                "can_read", "can_read_all", "can_create", "can_update", "can_update_all", "can_delete", "can_delete_all"
            )}
            defaults.update(values)
            AccessRule.objects.update_or_create(role=roles[code], resource=documents, defaults=defaults)

        demo_users = (
            ("admin@example.com", "Admin123!", "admin"),
            ("manager@example.com", "Manager123!", "manager"),
            ("user@example.com", "User123!", "user"),
        )
        for email, password, role_code in demo_users:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"first_name": role_code.title(), "last_name": "Demo"},
            )
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
            UserRole.objects.get_or_create(user=user, role=roles[role_code])
        self.stdout.write(self.style.SUCCESS("Demo data is ready"))

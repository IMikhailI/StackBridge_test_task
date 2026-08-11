from dataclasses import dataclass
from .models import AccessRule


@dataclass(frozen=True)
class EffectivePermissions:
    can_read: bool = False
    can_read_all: bool = False
    can_create: bool = False
    can_update: bool = False
    can_update_all: bool = False
    can_delete: bool = False
    can_delete_all: bool = False


PERMISSION_FIELDS = tuple(EffectivePermissions.__dataclass_fields__)


def get_effective_permissions(user, resource_code):
    rules = AccessRule.objects.filter(
        role__user_roles__user=user,
        resource__code=resource_code,
    ).values(*PERMISSION_FIELDS)
    combined = {field: False for field in PERMISSION_FIELDS}
    for rule in rules:
        for field in PERMISSION_FIELDS:
            combined[field] = combined[field] or rule[field]
    return EffectivePermissions(**combined)


def can_access(user, resource_code, action, owner_id=None):
    permissions = get_effective_permissions(user, resource_code)
    if action == "create":
        return permissions.can_create
    own_field = f"can_{action}"
    all_field = f"can_{action}_all"
    return getattr(permissions, all_field) or (
        getattr(permissions, own_field) and owner_id is not None and int(owner_id) == user.id
    )

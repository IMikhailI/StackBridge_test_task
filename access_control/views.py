from rest_framework.viewsets import ModelViewSet
from .models import AccessRule, BusinessResource, Role, UserRole
from .permissions import IsAdministrator
from .serializers import AccessRuleSerializer, BusinessResourceSerializer, RoleSerializer, UserRoleSerializer


class AdminModelViewSet(ModelViewSet):
    permission_classes = [IsAdministrator]


class RoleViewSet(AdminModelViewSet):
    queryset = Role.objects.all().order_by("id")
    serializer_class = RoleSerializer


class BusinessResourceViewSet(AdminModelViewSet):
    queryset = BusinessResource.objects.all().order_by("id")
    serializer_class = BusinessResourceSerializer


class AccessRuleViewSet(AdminModelViewSet):
    queryset = AccessRule.objects.select_related("role", "resource").all().order_by("id")
    serializer_class = AccessRuleSerializer


class UserRoleViewSet(AdminModelViewSet):
    queryset = UserRole.objects.select_related("user", "role").all().order_by("id")
    serializer_class = UserRoleSerializer

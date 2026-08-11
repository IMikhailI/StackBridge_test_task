from rest_framework.routers import DefaultRouter
from .views import AccessRuleViewSet, BusinessResourceViewSet, RoleViewSet, UserRoleViewSet


router = DefaultRouter()
router.register("roles", RoleViewSet)
router.register("resources", BusinessResourceViewSet)
router.register("rules", AccessRuleViewSet)
router.register("user-roles", UserRoleViewSet)
urlpatterns = router.urls

from rest_framework.routers import DefaultRouter

from apps.workspaces.api.views import WorkspaceMembershipViewSet

router = DefaultRouter()

router.register(
    "",
    WorkspaceMembershipViewSet,
    basename="workspace-memberships",
)

urlpatterns = router.urls

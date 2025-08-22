from rest_framework.routers import SimpleRouter
from rest_framework_nested.routers import NestedSimpleRouter
from django.urls import path, include

from tasks.views import PersonalTaskViewSet, TeamTaskViewSet
from users.views import TeamViewSet  # Добавляем вьюсет для команд


app_name = 'tasks'

router = SimpleRouter()
router.register(
    r'personal_tasks',
    PersonalTaskViewSet,
    basename='personal-tasks'
    )
router.register(
    r'teams',
    TeamViewSet,
    basename='teams'
    )

teams_router = NestedSimpleRouter(
    router,
    r'teams',
    lookup='team'
    )
teams_router.register(
    r'tasks',
    TeamTaskViewSet,
    basename='team-tasks'
    )

urlpatterns = [
    path('', include(router.urls)),
    path('', include(teams_router.urls)),
]

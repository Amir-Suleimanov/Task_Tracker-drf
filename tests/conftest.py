import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from tasks.models import Task
from users.models import Team, TeamMember


User = get_user_model()


@pytest.fixture
def api_client():
    """API-клиент с правильным тестовым сервером"""
    client = APIClient()
    client.base_url = "http://localhost:8000"
    return client


@pytest.fixture
def test_user(db):
    """Обычный пользователь"""
    return User.objects.create_user(username="testuser", password="password")


@pytest.fixture
def auth_client(api_client, test_user):
    """API-клиент с авторизованным пользователем"""
    api_client.force_authenticate(user=test_user)
    return api_client


@pytest.fixture
def team(db):
    """Создаёт команду"""
    return Team.objects.create(name="Test Team")


@pytest.fixture
def team_admin(db, team):
    """Создаёт администратора команды"""
    user = User.objects.create_user(username="admin", password="password")
    TeamMember.objects.create(user=user, team=team, role=TeamMember.Role.ADMIN)
    return user


@pytest.fixture
def team_member(db, team):
    """Обычный участник команды"""
    user = User.objects.create_user(username="member", password="password")
    TeamMember.objects.create(
        user=user,
        team=team,
        role=TeamMember.Role.MEMBER
    )
    return user


@pytest.fixture
def test_task(db, test_user):
    """Создаёт личную задачу"""
    return Task.objects.create(
        title="Test Task",
        description="Test Desc",
        created_by=test_user,
        assigned_to=test_user,
        due_date='2025-01-01T12:00:00Z'
        )


@pytest.fixture
def team_task(db, team_admin, team):
    """Создаёт командную задачу"""
    return Task.objects.create(
        title="Team Task",
        description="Task Desc",
        created_by=team_admin,
        team=team,
        due_date='2025-01-01T12:00:00Z'
    )

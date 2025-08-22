import pytest
from tasks.models import Task


@pytest.mark.django_db
def test_create_team_task(api_client, team_admin, team):
    """Тест: администратор может создать командную задачу"""
    api_client.force_authenticate(user=team_admin)
    response = api_client.post(f"/teams/{team.id}/tasks/", {
        "title": "Командная задача",
        "description": "Описание",
        "due_date": "2025-01-01T12:00:00Z",
    })
    assert response.status_code == 201
    assert Task.objects.filter(team=team).count() == 1


@pytest.mark.django_db
def test_member_cannot_create_team_task(api_client, team_member, team):
    """Тест: обычный участник НЕ может создавать задачи"""
    api_client.force_authenticate(user=team_member)
    assert team.id is not None, "ID команды не создан!"
    response = api_client.post(f"/teams/{team.id}/tasks/", {
        "title": "Попытка создать задачу",
        "description": "Не должен работать",
        "due_date": "2025-01-01T12:00:00Z",
    })
    assert response.status_code == 403


@pytest.mark.django_db
def test_get_team_tasks(api_client, team_admin, team, team_task):
    """Тест: администратор получает список командных задач"""
    api_client.force_authenticate(user=team_admin)
    response = api_client.get(f"/teams/{team.id}/tasks/")
    assert response.status_code == 200
    assert len(response.json()) == 1


@pytest.mark.django_db
def test_submit_team_task(api_client, team_admin, team_task):
    """Тест: сдача командной задачи"""
    api_client.force_authenticate(user=team_admin)
    response = api_client.post(
        path=f"/teams/{team_task.team.id}/tasks/{team_task.id}/submit/"
        )
    assert response.status_code == 200
    team_task.refresh_from_db()
    assert team_task.status == Task.Status.DONE

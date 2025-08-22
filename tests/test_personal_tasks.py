import pytest
from tasks.models import Task


@pytest.mark.django_db
def test_create_personal_task(auth_client):
    """Тест: создание личной задачи"""
    response = auth_client.post("/personal_tasks/", {
        "title": "Моя задача",
        "description": "Описание задачи",
        "due_date": "2025-01-01T12:00:00Z",
        "is_anonymous": False
    })
    assert response.status_code == 201
    assert Task.objects.count() == 1


@pytest.mark.django_db
def test_get_personal_tasks(auth_client, test_task):
    """Тест: получение списка личных задач"""
    response = auth_client.get("/personal_tasks/")
    assert response.status_code == 200
    assert len(response.json()) == 1


@pytest.mark.django_db
def test_update_personal_task(auth_client, test_task):
    """Тест: обновление личной задачи"""
    response = auth_client.patch(
        f"/personal_tasks/{test_task.id}/",
        {"title": "Обновлённая задача"}
    )
    assert response.status_code == 200
    test_task.refresh_from_db()
    assert test_task.title == "Обновлённая задача"


@pytest.mark.django_db
def test_delete_personal_task(auth_client, test_task):
    """Тест: удаление личной задачи"""
    response = auth_client.delete(f"/personal_tasks/{test_task.id}/")
    assert response.status_code == 204
    assert Task.objects.count() == 0

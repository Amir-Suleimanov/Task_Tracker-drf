# celery_tasks/tasks.py
from celery import shared_task
from django.utils import timezone
from .models import Task


@shared_task
def check_overdue_tasks():
    now = timezone.now()
    overdue_candidates = Task.objects.filter(
        due_date__lt=now,
        status__in=[Task.Status.CREATED, Task.Status.IN_PROGRESS]
    )
    count_overdue = overdue_candidates.count()

    for task in overdue_candidates:
        task.status = Task.Status.OVERDUE
        if task.assigned_to:
            user = task.assigned_to
            user.rating -= 1
            user.save()
        task.save()

    return f"Проверка на просроченные задачи завершена. \
        {count_overdue} задачи обновлены."

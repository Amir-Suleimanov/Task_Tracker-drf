from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver

from .models import Task, TaskActivity


@receiver(pre_save, sender=Task)
def store_previous_status(sender, instance, **kwargs):
    """
    Сохраняем предыдущий статус задачи в атрибут экземпляра.
    Если задача уже существует, достаём её текущее значение статуса из базы.
    """
    if instance.pk:
        try:
            previous = sender.objects.get(pk=instance.pk)
            instance._previous_status = previous.status
        except sender.DoesNotExist:
            instance._previous_status = None
    else:
        instance._previous_status = None


@receiver(post_save, sender=Task)
def create_task_activity(sender, instance, created, **kwargs):
    """
    Фиксируем создание и обновление задачи.
    При создании задачи фиксируем событие CREATE.
    При обновлении, если изменился статус, фиксируем событие:
      - OVER_DUE, если статус изменился на "Просрочена"
      - UPDATE, если статус изменился на другой.
    """
    if created:
        TaskActivity.objects.create(
            task=instance,
            user=instance.created_by,
            action=TaskActivity.Action.CREATE,
            details="Задача создана"
        )
    else:
        previous_status = getattr(instance, '_previous_status', None)
        if previous_status != instance.status:
            if instance.status == Task.Status.OVERDUE:
                action = TaskActivity.Action.OVER_DUE
                details = "Задача помечена как просроченная"
            else:
                action = TaskActivity.Action.UPDATE
                details = f"Статус изменён с {previous_status} \
                    на {instance.status}"
            TaskActivity.objects.create(
                task=instance,
                user=instance.assigned_to or instance.created_by,
                action=action,
                details=details
            )


@receiver(post_delete, sender=Task)
def create_task_activity_on_delete(sender, instance, **kwargs):
    """
    При удалении задачи фиксируем событие DELETE.
    """
    TaskActivity.objects.create(
        task=instance,
        user=instance.assigned_to or instance.created_by,
        action=TaskActivity.Action.DELETE,
        details="Задача удалена"
    )

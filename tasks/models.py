from django.db import models

from users.models import Team, User


class Task(models.Model):
    class Status(models.TextChoices):
        CREATED = 'CR', 'Создана'
        IN_PROGRESS = 'IP', 'В процессе'
        DONE = 'DN', 'Выполнена'
        OVERDUE = 'OD', 'Просрочено'

    title = models.CharField(max_length=100, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Создатель задачи',
        related_name='created_tasks'
    )
    assigned_to = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        verbose_name='Исполнитель',
        related_name='assigned_tasks'
    )
    team = models.ForeignKey(
        Team,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        verbose_name='Команда'
    )
    is_anonymous = models.BooleanField(
        default=False,
        verbose_name='Анонимность'
        )
    due_date = models.DateTimeField(verbose_name='Дедлайн')
    status = models.CharField(
        max_length=2,
        choices=Status.choices,
        default=Status.CREATED,
        verbose_name='Статус'
        )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
        )
    updated_at = models.DateTimeField(
        auto_now=True,
        blank=True,
        null=True,
        verbose_name='Дата последнего обновления'
        )

    def __str__(self):
        return f"{self.title}"

    class Meta:
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"


class TaskActivity(models.Model):
    class Action(models.TextChoices):
        CREATE = ('CR', 'Создание', )
        UPDATE = ('UP', 'Изменение', )
        DELETE = ('DL', 'Удаление', )
        OVER_DUE = ('OD', 'Просрочено')

    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        verbose_name='Задача'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь'
    )
    action = models.CharField(
        max_length=10,
        choices=Action.choices,
        default=Action.CREATE,
        verbose_name='Тип действия'
        )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата и время действия'
        )
    details = models.TextField(
        blank=True,
        verbose_name='Дополнительные сведения'
        )

    def __str__(self):
        return f"{self.action} - {self.task.title}"

    class Meta:
        verbose_name = "Действие"
        verbose_name_plural = "Действия"


class Comment(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        verbose_name='Задача'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь'
    )
    text = models.TextField(verbose_name='Текст комментария')
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
        )

    def __str__(self):
        return f"Комментарий к {self.task.title}"

    class Meta:
        verbose_name = "Комментарий"
        verbose_name_plural = "Комментарии"


class Notification(models.Model):
    class Type(models.TextChoices):
        Email = ('EM', 'Email')
        Telegram = ('TG', 'Telegram')
        PushNotification = ('NF', 'Push-уведомление')

    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        verbose_name='Задача'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Пользователь'
    )
    notification_text = models.TextField(null=True)
    notification_type = models.CharField(
        max_length=2,
        choices=Type.choices,
        default=Type.PushNotification,
        verbose_name='Тип уведомления'
        )
    timestamp = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Время отправки'
        )

    def __str__(self):
        return f"{self.notification_type} уведомление для {self.user.username}"

    class Meta:
        verbose_name = "Уведомление"
        verbose_name_plural = "Уведомления"

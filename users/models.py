from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    username = models.CharField(
        max_length=50,
        verbose_name='Имя пользователя',
        unique=True
        )
    email = models.EmailField(
        unique=True,
        verbose_name='Электронная почта'
        )
    rating = models.IntegerField(
        verbose_name='Рейтинг пользователя',
        default=100
        )
    telegram_id = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='ID пользователя в Telegram'
        )

    def __str__(self):
        return f"{self.username}"

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


class Team(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name='Название команды'
        )
    description = models.TextField(verbose_name='Описание команды')
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания команды'
        )
    members = models.ManyToManyField(
        User,
        through='TeamMember',
        blank=True,
        verbose_name='Участники команды'
        )

    def __str__(self):
        return f"{self.name}"

    class Meta:
        verbose_name = "Команда"
        verbose_name_plural = "Команды"


class TeamMember(models.Model):
    class Role(models.TextChoices):
        ADMIN = ('DR', 'Руководитель', )
        MEMBER = ('ME', 'Участник', )
        MANAGER = ('MA', 'Менеджер', )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Участник команды'
        )
    team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        verbose_name='Команда'
        )
    role = models.CharField(
        max_length=2,
        choices=Role.choices,
        default=Role.MEMBER,
        verbose_name='Роль пользователя в команде'
        )
    joined_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата присоединения'
        )

    def __str__(self):
        return f"{self.user} - {self.team}"

    class Meta:
        verbose_name = "Участник команды"
        verbose_name_plural = "Участники команды"

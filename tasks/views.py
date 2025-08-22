from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework import status

from django.utils import timezone
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q

from tasks.models import Task
from tasks.serializers import TeamTaskSerializer, TaskSerializer
from users.models import TeamMember


class PersonalTaskViewSet(ModelViewSet):
    """
    ViewSet для личных задач (team=None).
    Позволяет создавать, редактировать, удалять и получать личные задачи.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = TaskSerializer

    def get_queryset(self):
        """
        По умолчанию показываем все задачи без команды (team=None).
        """
        return Task.objects.filter(team=None)

    def perform_create(self, serializer):
        serializer.save(
            created_by=self.request.user,
            assigned_to=self.request.user,
            team=None,
            status=Task.Status.CREATED
        )

    def perform_update(self, serializer):
        """
        Если нужно, можно проверять права на изменение.
        Например, разрешить редактировать только автору задачи.
        """
        # Допустим, только автор может обновлять задачу
        task = self.get_object()
        if task.created_by != self.request.user:
            raise PermissionDenied("Вы не являетесь автором этой задачи.")
        serializer.save()

    def perform_destroy(self, instance):
        """
        Аналогично, можно проверять права на удаление.
        """
        if instance.created_by != self.request.user:
            raise PermissionDenied("Вы не являетесь автором этой задачи.")
        instance.delete()

    @action(
            detail=False,
            methods=['get'],
            url_path='all',
            url_name='all_tasks',
            permission_classes=[IsAuthenticated, IsAdminUser]
        )
    def all_tasks(self, request, *args, **kwargs):
        """Список всех задач, включая непубличные (только админам)"""
        queryset = Task.objects.all()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(
        detail=False,
        methods=['get'],
        url_path='my_tasks',
        url_name='user_tasks',
        permission_classes=[IsAuthenticated]
    )
    def user_tasks(self, request, *args, **kwargs):
        """Возвращает список всех задач, принадлежащих текущему пользователю"""
        queryset = Task.objects.filter(
            Q(created_by=request.user) | Q(assigned_to=request.user)
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def submit_task(self, request, pk=None):
        """
        Метод для сдачи личной задачи.
        Проверяет, что задачу сдаёт пользователь, которому она назначена.
        """
        task = self.get_object()

        if task.assigned_to != request.user:
            raise PermissionDenied(
                "Вы не являетесь назначенным исполнителем этой задачи."
                )

        if task.status != Task.Status.DONE:
            task.status = Task.Status.DONE
            task.save()
            if timezone.now() <= task.due_date:
                request.user.rating += 1
                request.user.save()
            return Response(
                {"detail": f"Задача '{task.title}' успешно сдана!"},
                status=status.HTTP_200_OK
                )
        return Response(
            {"detail": "Задача уже была сдана."},
            status=400
            )


class TeamTaskViewSet(ModelViewSet):
    """
    ViewSet для командных задач (team!=None).
    Создание, редактирование, удаление и получение задач, привязанных к \
    конкретной команде.
    """
    permission_classes = [IsAuthenticated]
    serializer_class = TeamTaskSerializer

    def get_queryset(self):
        team_pk = self.kwargs.get('team_pk')
        if team_pk:
            return Task.objects.filter(team_id=team_pk)
        return Task.objects.none()

    def get_serializer_context(self):
        context = super().get_serializer_context()
        team_pk = self.kwargs.get('team_pk')
        if team_pk:
            context['team_pk'] = team_pk
        return context

    def perform_create(self, serializer):
        """
        Перед созданием проверяем, что пользователь — член команды
        и обладает ролью ADMIN или MANAGER (логика в TeamTaskSerializer).
        """
        serializer.save()

    def perform_update(self, serializer):
        team_pk = self.kwargs.get('team_pk')
        if not team_pk:
            raise PermissionDenied("Не указана команда.")

        try:
            member = TeamMember.objects.get(
                user=self.request.user,
                team_id=team_pk
            )
        except ObjectDoesNotExist:
            raise PermissionDenied("Вы не состоите в этой команде.")

        if member.role not in [TeamMember.Role.ADMIN, TeamMember.Role.MANAGER]:
            raise PermissionDenied(
                "Недостаточно прав для редактирования задач."
                )

        serializer.save()

    def perform_destroy(self, instance):
        team_pk = self.kwargs.get('team_pk')
        try:
            member = TeamMember.objects.get(
                user=self.request.user,
                team_id=team_pk
                )
        except ObjectDoesNotExist:
            raise PermissionDenied("Вы не состоите в этой команде.")

        if member.role not in [TeamMember.Role.ADMIN, TeamMember.Role.MANAGER]:
            raise PermissionDenied("Недостаточно прав для удаления задач.")

        instance.delete()

    @action(
            detail=True,
            methods=['post'],
            url_path='submit',
            url_name='submit_task'
        )
    def submit_task(self, request, team_pk=None, pk=None):
        try:
            task = self.get_object()
        except Task.DoesNotExist:
            return Response(
                {"detail": "Задача не найдена."},
                status=status.HTTP_404_NOT_FOUND
            )
        try:
            TeamMember.objects.get(user=request.user, team_id=team_pk)
        except ObjectDoesNotExist:
            return Response(
                {"detail": "Вы не состоите в этой команде."},
                status=status.HTTP_403_FORBIDDEN
            )

        if task.assigned_to != request.user:
            raise PermissionDenied(
                "Вы не являетесь назначенным исполнителем этой задачи."
                )

        if task.status == Task.Status.DONE:
            return Response(
                {"detail": "Задача уже выполнена."},
                status=status.HTTP_400_BAD_REQUEST
            )

        task.status = Task.Status.DONE
        task.save()

        if timezone.now() <= task.due_date:
            request.user.rating += 1
            request.user.save()

        return Response(
            {"detail": f"Задача '{task.title}' успешно сдана!"},
            status=status.HTTP_200_OK
        )

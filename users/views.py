from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from users.models import Team
from users.serializers import TeamSerializer


class TeamViewSet(ModelViewSet):
    """
    ViewSet для управления командами.
    """
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        Возвращает список команд, в которых состоит текущий пользователь.
        """
        return Team.objects.filter(members=self.request.user)

    def perform_create(self, serializer):
        """
        Создаёт команду и автоматически добавляет создателя в неё как ADMIN.
        """
        team = serializer.save()
        team.members.add(self.request.user)
        team.save()

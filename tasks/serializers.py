from django.core.exceptions import ObjectDoesNotExist
from rest_framework import serializers

from tasks.models import Task
from users.models import Team, TeamMember, User


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = [
            'title',
            'description',
            'due_date',
            'status',
            'is_anonymous',
            'created_at'
            ]
        extra_kwargs = {
            'created_at': {'read_only': True},
            'updated_at': {'read_only': True},
            'status': {'read_only': True}
        }

    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        validated_data['status'] = Task.Status.CREATED
        validated_data['assigned_to'] = self.context['request'].user
        validated_data['team'] = None

        return super().create(validated_data)


class TeamTaskSerializer(serializers.ModelSerializer):
    """Сериализатор для создания командных задач"""

    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.none(), required=False
    )

    class Meta:
        model = Task
        fields = [
            'title',
            'description',
            'due_date', 'status',
            'assigned_to',
            'is_anonymous',
            'created_by',
            'created_at'
        ]
        extra_kwargs = {
            'created_by': {'read_only': True},
            'created_at': {'read_only': True},
            'status': {'read_only': True},
        }

    def __init__(self, *args, **kwargs):
        """Динамически фильтруем пользователей, доступных для назначения"""
        super().__init__(*args, **kwargs)

        request = self.context.get('request')
        team_pk = self.context.get('team_pk')

        if request and team_pk:
            try:
                team = Team.objects.get(pk=team_pk)
                self.fields['assigned_to'].queryset = team.members.all()
            except Team.DoesNotExist:
                pass

    def validate(self, attrs):
        """Проверяем, что пользователь состоит в команде и\
            может назначать исполнителя"""
        request = self.context['request']
        user = request.user
        team: Team = Team.objects.get(id=self.context['team_pk'])
        assigned_to = attrs.get('assigned_to')

        if not team:
            raise serializers.ValidationError(
                "Командная задача должна принадлежать команде."
                )

        if not team.members.filter(id=user.id).exists():
            raise serializers.ValidationError(
                "Вы не являетесь участником этой команды."
                )
        try:
            team_member = TeamMember.objects.get(user=user, team=team)
        except ObjectDoesNotExist:
            raise serializers.ValidationError(
                "Вы не являетесь участником этой команды."
                )

        # Проверяем роль пользователя
        if team_member.role not in [
            TeamMember.Role.ADMIN,
            TeamMember.Role.MANAGER
        ]:
            raise serializers.ValidationError(
                "Вы не можете управлять задачами."
                )

        if assigned_to and assigned_to not in team.members.all():
            raise serializers.ValidationError(
                "Исполнитель задачи должен быть участником этой команды."
                )

        return attrs

    def create(self, validated_data):
        """Создание задачи с автоматическим добавлением команды"""
        validated_data['created_by'] = self.context['request'].user
        validated_data['status'] = Task.Status.CREATED
        validated_data['team'] = Team.objects.get(id=self.context['team_pk'])
        return super().create(validated_data)

from rest_framework import serializers
from users.models import Team


class TeamSerializer(serializers.ModelSerializer):
    """
    Сериализатор для команд.
    """
    class Meta:
        model = Team
        fields = [
            'id',
            'name',
            'description',
            'created_at'
            ]
        read_only_fields = ['created_at']

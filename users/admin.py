from django.contrib import admin

from users.models import User, Team, TeamMember


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        'username',
        'email',
        'rating',
        'telegram_id'
        )


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'description',
        'created_at'
        )
    filter_horizontal = ['members']


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'team',
        'role',
        'joined_at'
        )

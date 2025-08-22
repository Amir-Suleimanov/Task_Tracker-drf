from django.contrib import admin

from tasks.models import Task, Comment, Notification, TaskActivity


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'description',
        'due_date',
        'status',
        'created_at',
        'updated_at',
        'created_by',
        'assigned_to',
        'team'
        )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'task',
        'user',
        'text',
        'created_at'
        )


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'task',
        'user',
        'notification_type',
        'timestamp',
        'notification_text'
        )


@admin.register(TaskActivity)
class TaskActivityAdmin(admin.ModelAdmin):
    list_display = (
        'task',
        'user',
        'action',
        'timestamp',
        'details'
        )

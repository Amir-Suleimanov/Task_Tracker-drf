from rest_framework.permissions import SAFE_METHODS, BasePermission


class TaskPermission(BasePermission):
    message = "У вас нет прав к этому заданию"

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        if request.user.is_authenticated:
            return True

        return False

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        if not request.user.is_authenticated:
            return False

        if request.method == 'POST':
            return True

        if request.method == 'PUT' or request.method == 'DELETE':
            if request.user == obj.created_by:
                return True

        return False

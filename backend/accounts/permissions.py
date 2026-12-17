from rest_framework.permissions import BasePermission

def is_manager(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name="Менеджеры").exists()
    )

class IsManager(BasePermission):
    message = "Рабочее место доступно только сотруднику."
    def has_permission(self, request, view):
        return is_manager(request.user)

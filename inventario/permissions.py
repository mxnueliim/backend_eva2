from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsConsultorReadOnly(BasePermission):
    def has_permission(self, request, view):
        u = request.user
        return u.is_authenticated and u.groups.filter(name='Consultor').exists() and request.method in SAFE_METHODS

class DenyAll(BasePermission):
    def has_permission(self, *args, **kwargs):
        return False

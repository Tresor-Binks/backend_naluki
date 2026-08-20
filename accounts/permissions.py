from rest_framework.permissions import BasePermission

from accounts.models import User


class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.CUSTOMER
        )


class IsProfessional(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.PROFESSIONAL
        )


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == User.Role.ADMIN
        )


class IsOwnerOfPlace(BasePermission):
    """
    Permission objet : vérifie que l'utilisateur connecté est bien le
    propriétaire (`owner_id`) du lieu concerné (obj peut être un Place, ou
    tout objet exposant un attribut `place` pointant vers un Place).
    """

    def has_object_permission(self, request, view, obj):
        place = obj if hasattr(obj, "owner_id") else getattr(obj, "place", None)
        if place is None:
            return False
        return place.owner_id == request.user.id

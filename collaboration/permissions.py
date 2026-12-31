""" Permissions for the collaboration app. """
from rest_framework import permissions


class IsAuthorOrAdmin(permissions.BasePermission):
    """ Anyone who can see a comment may read it; only its author or an admin may change it. """
    message = 'You can only edit or delete your own comments.'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author_id == request.user.id or request.user.is_superuser

""" Views for the collaboration app. """

from rest_framework import viewsets, permissions
from .models import Comment
from .permissions import IsAuthorOrAdmin
from .serializers import CommentSerializer


class CommentViewSet(viewsets.ModelViewSet):
    """ ViewSet for the Comment model. """
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated, IsAuthorOrAdmin]

    def get_queryset(self):
        # For simplicity, allow users to see all comments (customize as needed)
        return Comment.objects.all()

    def perform_create(self, serializer):
        # Set the comment's author as the current user
        serializer.save(author=self.request.user)

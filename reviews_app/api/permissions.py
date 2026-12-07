"""Restricts review writes to the review's creator."""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsReviewerOrRead(BasePermission):
    """
    Allows safe methods for every user and write methods only for the review's
    creator.
    """

    def has_object_permission(self, request, view, obj):
        """Returns True for safe methods or writes by the review's creator."""
        if request.method in SAFE_METHODS:
            return True
        return obj.reviewer == request.user

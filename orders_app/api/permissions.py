"""Permissions restricting order creation to customer users."""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerOrRead(BasePermission):
    """Allow safe methods for everyone and writes for customers only."""

    def has_permission(self, request, view):
        """Return True if the request is safe or the user is a customer."""
        if request.method in SAFE_METHODS:
            return True
        return request.user.type == 'customer'

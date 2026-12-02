"""Permissions for order creation by customers and updates by business owners."""

from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsCustomerOrRead(BasePermission):
    """Allow safe methods for everyone and writes for customers only."""

    def has_permission(self, request, view):
        """Return True if the request is safe or the user is a customer."""
        if request.method in SAFE_METHODS:
            return True
        return request.user.type == 'customer'


class IsBusinessOwner(BasePermission):
    """Allow object access only to the business user of the order."""

    def has_object_permission(self, request, view, obj):
        """Return True if the requesting user is the order's business user."""
        return request.user.id == obj.business_user.id

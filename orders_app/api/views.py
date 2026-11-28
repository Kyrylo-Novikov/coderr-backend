"""Views exposing the order list and creation endpoint."""

from django.db.models import Q
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from orders_app.models import Order
from .permissions import IsCustomerOrRead
from .serializers import OrderCreateListSerializer


class OrdersView(generics.ListCreateAPIView):
    """List the user's orders and create new ones from offer details."""
    permission_classes = [IsAuthenticated, IsCustomerOrRead]
    serializer_class = OrderCreateListSerializer

    def get_queryset(self):
        """Return the orders where the user is customer or business."""
        user = self.request.user
        return Order.objects.filter(
            Q(customer_user=user) | Q(business_user=user)
        )

    def perform_create(self, serializer):
        """Create the order with the requesting user as customer."""
        serializer.save(customer_user=self.request.user)

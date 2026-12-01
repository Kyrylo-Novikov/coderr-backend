"""Views exposing the order list, creation and status update endpoints."""

from django.db.models import Q
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, SAFE_METHODS
from orders_app.models import Order
from .permissions import IsCustomerOrRead, IsBusinessOwner
from .serializers import OrderCreateListSerializer, OrderPatchSerializer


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


class OrdersDetailView(generics.UpdateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderPatchSerializer
    permission_classes = [IsAuthenticated, IsBusinessOwner]
    lookup_url_kwarg = 'id'
    http_method_names = ["patch", "head", "options"]

"""Views exposing the order list, creation and status update endpoints."""

from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from orders_app.models import Order
from .permissions import IsCustomerOrRead, IsBusinessOwner
from .serializers import OrderCreateListSerializer, OrderPatchSerializer
from auth_app.models import CustomUser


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


class OrderInProgressView(APIView):
    """Show amount of in progress order for a specific business user"""
    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        get_object_or_404(CustomUser, id=business_user_id, type='business')
        order_count = Order.objects.filter(
            business_user=business_user_id, status='in_progress').count()
        return Response({"order_count": order_count}, status=status.HTTP_200_OK)


class OrderCompletedView(APIView):
    """Show amount of completed order for a specific business user"""
    permission_classes = [IsAuthenticated]

    def get(self, request, business_user_id):
        get_object_or_404(CustomUser, id=business_user_id, type='business')
        order_count = Order.objects.filter(
            business_user=business_user_id, status='completed').count()
        return Response({
            "completed_order_count": order_count
        }, status=status.HTTP_200_OK)

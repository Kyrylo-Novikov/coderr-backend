"""URL routes for the orders API."""

from django.urls import path
from .views import OrdersView, OrdersDetailView

urlpatterns = [
    path('orders/', OrdersView.as_view(), name='orders-list'),
    path('orders/<int:id>/', OrdersDetailView.as_view(), name='orders-detail'),

]

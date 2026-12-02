"""URL routes for the orders API."""

from django.urls import path
from .views import OrdersView, OrdersDetailView, OrderInProgressView

urlpatterns = [
    path('orders/', OrdersView.as_view(), name='orders-list'),
    path('orders/<int:id>/', OrdersDetailView.as_view(), name='orders-detail'),
    path('order-count/<int:business_user_id>/',
         OrderInProgressView.as_view(), name='order-count')

]

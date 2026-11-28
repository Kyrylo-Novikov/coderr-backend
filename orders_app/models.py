"""Order model for offers booked by customers."""

from django.db import models
from auth_app.models import CustomUser


class Order(models.Model):
    """Store a snapshot of a booked offer detail as an order."""
    customer_user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="order_as_customer")
    business_user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name="order_as_business")
    title = models.CharField(max_length=50)
    revisions = models.IntegerField()
    delivery_time_in_days = models.IntegerField()
    price = models.DecimalField(
        decimal_places=2, max_digits=10, )
    features = models.JSONField(default=list)
    offer_type = models.CharField(max_length=100)
    STATUS = (('in_progress', 'in_progress'), ('completed', 'completed'))
    status = models.CharField(
        choices=STATUS, default='in_progress', max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

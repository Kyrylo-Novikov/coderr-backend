"""Serializers mapping a referenced offer detail to an order instance."""

from django.shortcuts import get_object_or_404
from rest_framework import serializers
from offers_app.models import OfferDetail
from orders_app.models import Order


class OrderCreateListSerializer(serializers.ModelSerializer):
    """Create orders by copying a referenced offer detail snapshot."""
    offer_detail_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Order
        fields = ["id", "offer_detail_id",
                  "customer_user",
                  "business_user",
                  "title",
                  "revisions",
                  "delivery_time_in_days",
                  "price",
                  "features",
                  "offer_type",
                  "status",
                  "created_at",
                  "updated_at"]

        read_only_fields = ["id", "customer_user",
                            "business_user",
                            "title",
                            "revisions",
                            "delivery_time_in_days",
                            "price",
                            "features",
                            "offer_type",
                            "status",
                            "created_at",
                            "updated_at"]

    def validate_offer_detail_id(self, value):
        """Return the offer detail matching the given id."""
        return get_object_or_404(OfferDetail, id=value)

    def create(self, validate_data):
        """Create an order from the referenced offer detail snapshot."""
        offer_detail = validate_data.pop('offer_detail_id')
        return Order.objects.create(
            **validate_data,
            business_user=offer_detail.offer.user,
            title=offer_detail.title,
            revisions=offer_detail.revisions,
            delivery_time_in_days=offer_detail.delivery_time_in_days,
            price=offer_detail.price,
            features=offer_detail.features,
            offer_type=offer_detail.offer_type)

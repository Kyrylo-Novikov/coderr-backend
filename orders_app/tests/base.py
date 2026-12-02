"""Shared fixtures for the orders API tests."""

from rest_framework.authtoken.models import Token

from auth_app.models import CustomUser
from offers_app.tests.base import BaseTestSetUp
from orders_app.models import Order


class OrderTestSetUp(BaseTestSetUp):
    """Provide a customer user and a helper that builds orders."""

    def setUp(self):
        """Create a customer with a token and an offer with its details."""
        super().setUp()
        self.customer_user = CustomUser.objects.create_user(
            username="customerExampleUsername",
            email="customerExample@mail.de",
            password="customerExamplePassword",
            type="customer",
        )
        self.offer, self.detail = self.create_offer(self.business_user)
        self.customer_user_token = Token.objects.create(
            user=self.customer_user)
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.customer_user_token.key)

    def create_order(self, customer_user=None, business_user=None,
                     status="in_progress"):
        """Create an order from the offer detail snapshot values."""
        return Order.objects.create(
            customer_user=customer_user or self.customer_user,
            business_user=business_user or self.business_user,
            title=self.detail.title,
            revisions=self.detail.revisions,
            delivery_time_in_days=self.detail.delivery_time_in_days,
            price=self.detail.price,
            features=self.detail.features,
            offer_type=self.detail.offer_type,
            status=status,
        )

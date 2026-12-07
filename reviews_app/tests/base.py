"""Shared fixtures for the reviews API tests."""

from rest_framework.authtoken.models import Token

from auth_app.models import CustomUser
from offers_app.tests.base import BaseTestSetUp


class ReviewSetUp(BaseTestSetUp):
    """Adds a customer with an auth token to the shared fixtures."""

    def setUp(self):
        """Creates the customer and authenticates the test client."""
        super().setUp()
        self.customer_user = CustomUser.objects.create_user(
            username="customerExampleUsername",
            email="customerExample@mail.de",
            password="customerExamplePassword",
            type="customer",
        )
        self.customer_user_token = Token.objects.create(
            user=self.customer_user)
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.customer_user_token.key)

from rest_framework.authtoken.models import Token

from auth_app.models import CustomUser
from offers_app.tests.base import BaseTestSetUp


class ReviewSetUp(BaseTestSetUp):

    """Create a customer with a token and an offer with its details."""

    def setUp(self):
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

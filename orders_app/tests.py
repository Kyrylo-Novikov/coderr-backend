"""Tests for the orders list and creation endpoint."""

from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from offers_app.tests.base import BaseTestSetUp
from auth_app.models import CustomUser
from orders_app.models import Order


class OrderTest(BaseTestSetUp, APITestCase):
    """Test creating and listing orders."""

    def setUp(self):
        """Set up the orders URL, a customer user and a business offer."""
        super().setUp()
        customer_user_data = {
            "username": "customerExampleUsername",
            "email": "customerExample@mail.de",
            "password": "customerExamplePassword",
            "type": "customer",
        }
        self.url = reverse('orders-list')
        self.customer_user = CustomUser.objects.create_user(
            **customer_user_data)
        self.offer, self.detail = self.create_offer(self.business_user)
        self.customer_user_token = Token.objects.create(
            user=self.customer_user)
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.customer_user_token.key)

    def create_order(self, customer_user=None, business_user=None):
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
        )

    def test_get_orders_returns_empty_list_for_customer(self):
        """Return an empty list for a customer without orders."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_get_orders_returns_only_own_orders_for_customer(self):
        """Return only the orders where the user is the customer."""
        own_order = self.create_order(customer_user=self.customer_user)
        other_customer = CustomUser.objects.create_user(
            username="otherCustomerUsername",
            email="otherCustomer@mail.de",
            password="otherCustomerPassword",
            type="customer",
        )
        self.create_order(customer_user=other_customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], own_order.id)

    def test_get_orders_returns_orders_for_business_user(self):
        """Return only the orders where the user is the business user."""
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        own_order = self.create_order(business_user=self.business_user)
        other_business = CustomUser.objects.create_user(
            username="otherBusinessUsername",
            email="otherBusiness@mail.de",
            password="otherBusinessPassword",
            type="business",
        )
        self.create_order(business_user=other_business)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], own_order.id)

    def test_get_orders_unauthenticated(self):
        """Reject get requests from an unauthenticated user."""
        self.client.credentials()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("detail", response.data)

    def test_get_orders_response_schema(self):
        """Return the order fields without the write-only offer detail id."""
        self.create_order()
        response = self.client.get(self.url)
        self.assertEqual(
            set(response.data[0].keys()),
            {"id", "customer_user", "business_user", "title", "revisions",
             "delivery_time_in_days", "price", "features", "offer_type",
             "status", "created_at", "updated_at"},
        )
        self.assertNotIn("offer_detail_id", response.data[0])
        self.assertIsInstance(response.data[0]["price"], str)

    def test_post_order(self):
        """Create an order from an offer detail and copy its snapshot data."""
        payload = {
            "offer_detail_id":  self.detail.id
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.detail.refresh_from_db()
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.get()
        self.assertEqual(
            set(response.data.keys()),
            {"id", "customer_user", "business_user", "title", "revisions",
             "delivery_time_in_days", "price", "features", "offer_type",
             "status", "created_at", "updated_at"},
        )
        self.assertNotIn("offer_detail_id", response.data)
        self.assertEqual(response.data["title"], self.detail.title)
        self.assertEqual(response.data["revisions"], self.detail.revisions)
        self.assertEqual(
            response.data["delivery_time_in_days"],
            self.detail.delivery_time_in_days)
        self.assertEqual(response.data["price"], str(self.detail.price))
        self.assertEqual(response.data["features"], self.detail.features)
        self.assertEqual(response.data["offer_type"], self.detail.offer_type)
        self.assertEqual(order.status, "in_progress")
        self.assertEqual(response.data["status"], "in_progress")
        self.assertIsNotNone(response.data["created_at"])
        self.assertIsNotNone(response.data["updated_at"])
        self.assertEqual(order.customer_user, self.customer_user)
        self.assertEqual(order.business_user, self.business_user)

    def test_post_order_unauthenticated(self):
        """Reject post requests from an unauthenticated user."""
        self.client.credentials()
        payload = {
            "offer_detail_id":  self.detail.id
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(response.data["detail"],
                         "Authentication credentials were not provided.")

    def test_post_order_not_customer_user(self):
        """Reject post requests from a business user."""
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        payload = {
            "offer_detail_id":  self.detail.id
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)
        self.assertEqual(Order.objects.count(), 0)

    def test_post_order_not_found(self):
        """Reject post requests for a non-existing offer detail."""
        payload = {
            "offer_detail_id":  55
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)
        self.assertEqual(Order.objects.count(), 0)

"""Tests for listing and creating orders."""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import CustomUser
from orders_app.models import Order

from .base import OrderTestSetUp


class OrdersTests(OrderTestSetUp, APITestCase):
    """Test the orders list and the order creation endpoint."""

    def setUp(self):
        """Set the orders list URL used by the GET and POST tests."""
        super().setUp()
        self.url = reverse('orders-list')

    def test_get_orders_returns_empty_list_for_customer(self):
        """Return an empty list for a customer without orders (HTTP 200)."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_get_orders_returns_only_own_orders_for_customer(self):
        """Return only the orders where the user is the customer (HTTP 200)."""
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
        """Return only the orders where the user is the business user (HTTP 200)."""
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.business_token.key)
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
        """Reject GET requests from an unauthenticated user, expecting HTTP 401."""
        self.client.credentials()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("detail", response.data)

    def test_get_orders_response_schema(self):
        """Return the order fields without the write-only offer detail id (HTTP 200)."""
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
        """Create an order from an offer detail and copy its snapshot data (HTTP 201)."""
        payload = {
            "offer_detail_id": self.detail.id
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
        """Reject POST requests from an unauthenticated user, expecting HTTP 401."""
        self.client.credentials()
        payload = {
            "offer_detail_id": self.detail.id
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(response.data["detail"],
                         "Authentication credentials were not provided.")

    def test_post_order_rejected_for_business_user(self):
        """Reject POST requests from a business user, expecting HTTP 403."""
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.business_token.key)
        payload = {
            "offer_detail_id": self.detail.id
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)
        self.assertEqual(Order.objects.count(), 0)

    def test_post_order_with_unknown_offer_detail(self):
        """Reject POST requests for a non-existing offer detail, expecting HTTP 404."""
        payload = {
            "offer_detail_id": 55
        }
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)
        self.assertEqual(Order.objects.count(), 0)

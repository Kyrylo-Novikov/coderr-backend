"""Tests the order counts of a business user."""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import CustomUser

from .base import OrderTestSetUp


class OrderInProgressCountTests(OrderTestSetUp, APITestCase):
    """Tests the in progress order count endpoint for a specific business user."""

    def setUp(self):
        """Set the in progress order count URL for the default business user."""
        super().setUp()
        self.url = reverse(
            'order-count', kwargs={'business_user_id': self.business_user.id})

    def test_get_order_count(self):
        """Count only in progress orders of the requested business user (HTTP 200)."""
        self.create_order()
        self.create_order(status="completed")
        other_business_user = CustomUser.objects.create_user(
            username="otherBusinessUsername",
            email="otherBusiness@mail.de",
            password="otherBusinessPassword",
            type="business",
        )
        self.create_order(business_user=other_business_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"order_count": 1})

    def test_get_order_count_unauthenticated(self):
        """Reject the order count request without a token, expecting HTTP 401."""
        self.client.credentials()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)
        self.assertNotIn('order_count', response.data)

    def test_get_order_count_rejects_customer_id(self):
        """Reject an order count request for a customer id, expecting HTTP 404."""
        url = reverse(
            'order-count', kwargs={'business_user_id': self.customer_user.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)
        self.assertNotIn('order_count', response.data)


class OrderCompletedCountTests(OrderTestSetUp, APITestCase):
    """Tests the completed order count endpoint for a specific business user."""

    def setUp(self):
        """Set the completed order count URL for the default business user."""
        super().setUp()
        self.url = reverse('completed-order-count',
                           kwargs={'business_user_id': self.business_user.id})

    def test_get_completed_order_count(self):
        """Count completed orders of the requested business user(HTTP 200)."""
        self.create_order()
        self.create_order(status="completed")
        other_business_user = CustomUser.objects.create_user(
            username="otherBusinessUsername",
            email="otherBusiness@mail.de",
            password="otherBusinessPassword",
            type="business",
        )
        self.create_order(business_user=other_business_user,
                          status="completed")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {'completed_order_count': 1})

    def test_get_completed_order_count_unauthenticated(self):
        """
        Reject the completed order count request without a token, expecting HTTP 401.
        """
        self.client.credentials()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)
        self.assertNotIn('completed_order_count', response.data)

    def test_get_completed_order_count_rejects_customer_id(self):
        """Reject an order count request for a customer id, expecting HTTP 404."""
        url = reverse('completed-order-count',
                      kwargs={'business_user_id': self.customer_user.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)
        self.assertNotIn('completed_order_count', response.data)

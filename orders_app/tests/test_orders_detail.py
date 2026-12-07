"""Tests for updating a single order."""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .base import OrderTestSetUp


class OrdersDetailTests(OrderTestSetUp, APITestCase):
    """Test the order status update endpoint."""

    def test_patch_order(self):
        """Update the order status and return the full representation (HTTP 200)."""
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.business_token.key)
        payload = {"status": 'completed'}
        order = self.create_order()
        url = reverse('orders-detail', kwargs={'id': order.id})
        response = self.client.patch(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        order.refresh_from_db()
        self.assertEqual(response.data['status'], payload['status'])
        self.assertEqual(order.status, 'completed')

        expected_data = {
            "id": order.id,
            "customer_user": order.customer_user.id,
            "business_user": order.business_user.id,
            "title": order.title,
            "revisions": order.revisions,
            "delivery_time_in_days": order.delivery_time_in_days,
            "price": str(order.price),
            "features": order.features,
            "offer_type": order.offer_type,
            "status": "completed",
            "created_at": response.data["created_at"],
            "updated_at": response.data["updated_at"],
        }
        self.assertEqual(response.data, expected_data)

    def test_patch_order_unauthenticated(self):
        """Reject PATCH requests from an unauthenticated user, expecting HTTP 401."""
        self.client.credentials()
        payload = {"status": 'completed'}
        order = self.create_order()
        url = reverse('orders-detail', kwargs={'id': order.id})
        response = self.client.patch(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        order.refresh_from_db()
        self.assertNotIn('status', response.data)
        self.assertNotEqual(order.status, 'completed')

    def test_patch_order_rejected_for_non_owner(self):
        """
        Reject PATCH requests from a user who is not the business user,
        expecting HTTP 403.
        """
        payload = {"status": 'completed'}
        order = self.create_order()
        url = reverse('orders-detail', kwargs={'id': order.id})
        response = self.client.patch(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_patch_order_not_found(self):
        """Reject PATCH requests when the order id does not exist, expecting HTTP 404."""
        payload = {"status": 'completed'}
        url = reverse('orders-detail', kwargs={'id': 99999})
        response = self.client.patch(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn("detail", response.data)

    def test_patch_order_with_wrong_values(self):
        """
        Reject PATCH requests with missing or invalid status values (HTTP 400).
        """
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.business_token.key)
        order = self.create_order()
        url = reverse('orders-detail', kwargs={'id': order.id})

        for test_case in ({"status": "invalid_status"}, {"status": 468461}, {}):
            with self.subTest(test_case):
                response = self.client.patch(url, test_case, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                order.refresh_from_db()
                self.assertEqual(order.status, "in_progress")
                self.assertIn("status", response.data)

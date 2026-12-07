"""Tests for updating and deleting a single review."""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from reviews_app.models import Review

from .base import ReviewSetUp


class ReviewDetailTests(ReviewSetUp, APITestCase):
    """
    Tests update and delete for the review detail endpoint.
    """

    def setUp(self):
        """Uses the user set-ups to create a review for the tests."""
        super().setUp()
        self.review = Review.objects.create(
            business_user=self.business_user,
            reviewer=self.customer_user,
            rating=3,
            description="Review for the test",
        )
        self.url = reverse('reviews-detail', kwargs={'id': self.review.id})

    def test_patch_review(self):
        """Updates the review (HTTP 200)."""
        payload = {'rating': 5, 'description': "Das ist ein Update Test"}
        response = self.client.patch(self.url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.review.refresh_from_db()
        self.assertEqual(self.review.rating, 5)
        self.assertEqual(self.review.description, "Das ist ein Update Test")

    def test_patch_review_unauthenticated(self):
        """Rejects requests from an unauthenticated user (HTTP 401)."""
        self.client.credentials()
        payload = {'rating': 5, 'description': "Das ist ein Update Test"}
        response = self.client.patch(self.url, payload, format='json')
        self.assertEqual(response.status_code,
                         status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)

    def test_patch_review_bad_request(self):
        """
        Rejects the update request when the values are not valid (HTTP 400).
        """
        invalid_cases = [("empty_payload", {}, 'non_field_errors'),
                         ("description_too_long", {
                          'description': 'a'*301}, 'description'),
                         ("rating_too_high", {
                             "rating": 8, }, "rating"),
                         ("rating_too_low", {
                             "rating": 0, }, "rating"),
                         ("empty_description", {'description': ""}, 'description')]
        for title, payload, expected_field in invalid_cases:
            with self.subTest(case=title):
                response = self.client.patch(self.url, payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn(expected_field, response.data)

    def test_patch_review_from_other_user(self):
        """
        Rejects the update request when the user is not the review creator
        (HTTP 403).
        """
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.business_token.key)
        payload = {'rating': 5, 'description': "Das ist ein Update Test"}
        response = self.client.patch(self.url, payload, format='json')
        self.assertEqual(response.status_code,
                         status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_patch_not_existing_review(self):
        """Rejects PATCH requests for non-existing reviews (HTTP 404)."""
        url = reverse('reviews-detail', kwargs={'id': 9999})
        payload = {'rating': 5, 'description': "Das ist ein Update Test"}
        response = self.client.patch(url, payload, format='json')
        self.assertEqual(response.status_code,
                         status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)

    def test_delete_review(self):
        """Deletes the review (HTTP 204)."""
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())

    def test_delete_unauthenticated(self):
        """Rejects DELETE requests from an unauthenticated user (HTTP 401)."""
        self.client.credentials()
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)

    def test_delete_from_other_user(self):
        """
        Rejects the delete request when the user is not the review creator
        (HTTP 403).
        """
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.business_token.key)
        response = self.client.delete(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_delete_not_existing_review(self):
        """Rejects DELETE requests for non-existing reviews (HTTP 404)."""
        url = reverse('reviews-detail', kwargs={'id': 9999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertIn('detail', response.data)

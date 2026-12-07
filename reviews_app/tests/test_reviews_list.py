"""Tests for listing and creating reviews."""

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from auth_app.models import CustomUser
from reviews_app.models import Review

from .base import ReviewSetUp


class ReviewTest(ReviewSetUp, APITestCase):
    """Tests the reviews list endpoint."""

    def setUp(self):
        """Builds the list URL shared by the tests."""
        self.url = reverse('reviews-list')
        return super().setUp()

    def test_create_reviews(self):
        """Create a review as a customer and return it (HTTP 201)."""
        payloade = {
            "business_user": self.business_user.id,
            "rating": 4,
            "description": "Alles war toll!"
        }
        response = self.client.post(self.url, payloade, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['business_user'], self.business_user.id)
        self.assertEqual(response.data['rating'], 4)
        self.assertEqual(response.data['description'], "Alles war toll!")

    def test_create_reviews_unauthenticated(self):
        """Rejects creation by an unauthenticated user (HTTP 401)."""
        self.client.credentials()
        payloade = {
            "business_user": self.business_user.id,
            "rating": 4,
            "description": "Alles war toll!"
        }
        response = self.client.post(self.url, payloade, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('detail', response.data)

    def test_create_reviews_from_business_user(self):
        """Rejects creation by a business user (HTTP 403)."""
        self.client.credentials(
            HTTP_AUTHORIZATION='Token ' + self.business_token.key)
        url = reverse('reviews-list')
        payloade = {
            "business_user": self.business_user.id,
            "rating": 4,
            "description": "Alles war toll!"
        }
        response = self.client.post(url, payloade, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn('detail', response.data)

    def test_create_reviews_bad_request_double_review(self):
        """Rejects a second review for the same business user (HTTP 400)."""
        payloade = {
            "business_user": self.business_user.id,
            "rating": 4,
            "description": "Alles war toll!"}
        response = self.client.post(self.url, payloade, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.post(self.url, payloade, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_reviews_bad_request_wrong_values(self):
        """Rejects creation with invalid payloads (HTTP 400)."""
        url = reverse('reviews-list')
        invalid_cases = [("empty_payload", {}, "business_user"),
                         ("missing_business_user", {
                             "rating": 4, "description": "Alles war toll!"}, "business_user"),
                         ("missing_rating", {
                             "business_user": self.business_user.id, "description": "Alles war toll!"}, "rating"),
                         ("missing_description", {
                             "business_user": self.business_user.id, "rating": 4}, "description"),
                         ("rating_out_of_range", {
                          "business_user": self.business_user.id, "rating": 8, "description": "Alles war toll!"}, "rating"),
                         ("non_existent_business_user", {
                          "business_user": 9999, "rating": 4, "description": "Alles war toll!"}, "business_user")
                         ]

        for title, payload, expexted_field in invalid_cases:
            with self.subTest(case=title):
                response = self.client.post(url, payload, format='json')
                self.assertEqual(response.status_code,
                                 status.HTTP_400_BAD_REQUEST)
                self.assertIn(expexted_field, response.data)

    def test_get_reviews(self):
        """Returns the review list (HTTP 200)."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_get_reviews_unauthenticated(self):
        """Rejects anonymous access to the review list (HTTP 401)."""
        self.client.credentials()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_filter_reviews_by_business_user(self):
        """Returns only the reviews of the requested business user (HTTP 200)."""
        matching_review = Review.objects.create(
            business_user=self.business_user, reviewer=self.customer_user, rating=3, description="The right review")

        other_business_user = CustomUser.objects.create_user(
            username="other_biseness_U", email="other_biseness@mail.de", password="12345", type="business")

        Review.objects.create(business_user=other_business_user,
                              reviewer=self.customer_user, rating=1, description="Der ist nicht zu sehen")
        response = self.client.get(
            self.url, {"business_user": self.business_user.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_filter_reviews_by_reviewer(self):
        """Returns only the reviews of the requested reviewer (HTTP 200)."""
        Review.objects.create(
            business_user=self.business_user, reviewer=self.customer_user, rating=3, description="The right review")

        other_customer_user = CustomUser.objects.create_user(
            username="other_biseness_U", email="other_biseness@mail.de", password="12345", type="customer")

        Review.objects.create(business_user=self.business_user,
                              reviewer=other_customer_user, rating=1, description="Der ist nicht zu sehen"),
        response = self.client.get(
            self.url, {"reviewer": self.customer_user.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_reviews_ordering(self):
        """Orders reviews by the requested field (HTTP 200)."""
        Review.objects.create(
            business_user=self.business_user, reviewer=self.customer_user, rating=3, description="The right review")

        other_customer_user = CustomUser.objects.create_user(
            username="other_biseness_U", email="other_biseness@mail.de", password="12345", type="customer")

        Review.objects.create(business_user=self.business_user,
                              reviewer=other_customer_user, rating=1, description="Der ist nicht zu sehen")
        response = self.client.get(self.url, {'ordering': '-rating'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['rating'], 3)
        self.assertEqual(response.data[1]['rating'], 1)

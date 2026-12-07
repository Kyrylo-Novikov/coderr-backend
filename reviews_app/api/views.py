"""Views exposing the review list, creation, update and delete endpoints."""

from rest_framework import generics, views, status, filters, mixins

from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from django_filters.rest_framework import DjangoFilterBackend

from .serializers import ReviewSerializer, ReviewUpdateDeleteSerializer
from orders_app.api.permissions import IsCustomerOrRead
from reviews_app.models import Review
from .permissions import IsReviewerOrRead


class ReviewView(generics.ListCreateAPIView):
    """Lists reviews and lets a customer create one."""
    permission_classes = [IsAuthenticated, IsCustomerOrRead]
    serializer_class = ReviewSerializer
    queryset = Review.objects.all()
    filter_backends = [DjangoFilterBackend,
                       filters.OrderingFilter]
    ordering_fields = ['updated_at', 'rating']
    ordering = ['-updated_at', '-rating']
    filterset_fields = ['business_user', 'reviewer']

    def perform_create(self, serializer):
        """Creates the review as the requesting user and rejects duplicates."""
        business_user = serializer.validated_data.get('business_user')
        existing_review = Review.objects.filter(
            reviewer=self.request.user, business_user=business_user).exists()
        if existing_review:
            raise ValidationError({'detail': 'Review alrady exists'})
        serializer.save(reviewer=self.request.user)


class ReviewDetailView(mixins.UpdateModelMixin,
                       generics.GenericAPIView,
                       mixins.DestroyModelMixin):
    """Updates and deletes a single review."""
    queryset = Review.objects.all()
    lookup_url_kwarg = 'id'
    serializer_class = ReviewUpdateDeleteSerializer
    permission_classes = [IsAuthenticated, IsReviewerOrRead]

    def patch(self, request, *args, **kwargs):
        """Partially updates the review."""
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        """Deletes the review."""
        return super().destroy(request, *args, **kwargs)

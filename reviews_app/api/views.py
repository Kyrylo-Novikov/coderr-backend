from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, mixins
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from orders_app.api.permissions import IsCustomerOrRead
from reviews_app.models import Review

from .permissions import IsReviewerOrRead
from .serializers import ReviewSerializer, ReviewUpdateDeleteSerializer


class ReviewView(generics.ListCreateAPIView):
    """
    Show and create reviews of a spezific business user
    """
    permission_classes = [IsAuthenticated, IsCustomerOrRead]
    serializer_class = ReviewSerializer
    queryset = Review.objects.all()
    filter_backends = [DjangoFilterBackend,
                       filters.OrderingFilter]
    ordering_fields = ['updated_at', 'rating']
    ordering = ['-updated_at', '-rating']
    filterset_fields = ['business_user', 'reviewer']

    def perform_create(self, serializer):
        """Create the review with the requesting user as reviewer."""
        business_user = serializer.validated_data.get('business_user')
        existing_review = Review.objects.filter(
            reviewer=self.request.user, business_user=business_user).exists()
        if existing_review:
            raise ValidationError({'detail': 'Review alrady exists'})
        serializer.save(reviewer=self.request.user)


class ReviewDetailView(mixins.UpdateModelMixin,
                       generics.GenericAPIView,
                       mixins.DestroyModelMixin):
    """Api view for updating and deleting of reviews."""
    queryset = Review.objects.all()
    lookup_url_kwarg = 'id'
    serializer_class = ReviewUpdateDeleteSerializer
    permission_classes = [IsAuthenticated, IsReviewerOrRead]

    def patch(self, request, *args, **kwargs):
        return self.partial_update(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

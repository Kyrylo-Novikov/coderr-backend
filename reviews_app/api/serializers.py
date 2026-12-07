"""Serializers for listing, creating, updating and deleting reviews."""

from rest_framework import serializers
from reviews_app.models import Review
from auth_app.models import CustomUser


class ReviewSerializer(serializers.ModelSerializer):
    """Serializes reviews for the list and create endpoints."""
    business_user = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.all())
    rating = serializers.IntegerField(min_value=1, max_value=5)

    class Meta:
        model = Review
        fields = [
            "id",
            "business_user",
            "reviewer",
            "rating",
            "description",
            "created_at",
            "updated_at"
        ]
        read_only_fields = ["id", "reviewer", "created_at", "updated_at"]


class ReviewUpdateDeleteSerializer(ReviewSerializer):
    """
    Serializes reviews for updates, exposing rating and description only.
    """
    business_user = serializers.PrimaryKeyRelatedField(read_only=True)

    def validate(self, attrs):
        """Rejects updates that change neither rating nor description."""
        if 'rating' in attrs or 'description' in attrs:
            return super().validate(attrs)
        raise serializers.ValidationError('review inputs are not valide')

from rest_framework import serializers

from auth_app.models import CustomUser
from reviews_app.models import Review


class ReviewSerializer(serializers.ModelSerializer):
    """Serializes a review for create and list requests"""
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
    """Serializes a review for update and delete requests, allow rating and description updates only """
    business_user = serializers.PrimaryKeyRelatedField(read_only=True)

    def validate(self, attrs):
        if 'rating' in attrs or 'description' in attrs:
            return super().validate(attrs)
        raise serializers.ValidationError('review inputs are not valide')

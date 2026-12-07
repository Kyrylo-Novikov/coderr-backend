from rest_framework import serializers

from django.db.models import Avg
from profile_app.models import Profile
from offers_app.models import Offer
from auth_app.models import CustomUser
from reviews_app.models import Review


class ProfileSerializer(serializers.ModelSerializer):
    """
    Serializes a profile togehter with the user data from the frontend needs

    first_name, last_name and email are writeble and stored on the related user. All other user fields(is,username,type) are read-only
    """
    user = serializers.IntegerField(source='user.id', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    first_name = serializers.CharField(
        source='user.first_name', allow_blank=True)
    last_name = serializers.CharField(
        source='user.last_name', allow_blank=True)
    email = serializers.EmailField(source='user.email')
    type = serializers.CharField(source='user.type', read_only=True)

    class Meta:
        model = Profile
        fields = ['user', 'username', 'first_name',
                  'last_name', 'file', 'location', 'tel', 'description', 'working_hours', 'type', 'email', 'created_at']

    def update(self, instance, validated_data):
        """
        Writes the nested user data to the related user, then updates the profile.
        """
        user_data = validated_data.pop('user', {})
        if user_data:
            user = instance.user
            for attr, value in user_data.items():
                setattr(user, attr, value)
            user.save()
        return super().update(instance, validated_data)


class ProfilesTypeSerializer(serializers.ModelSerializer):
    """Serialize the whole profile fields."""
    user = serializers.IntegerField(source='user.id', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    first_name = serializers.CharField(
        source='user.first_name', allow_blank=True)
    last_name = serializers.CharField(
        source='user.last_name', allow_blank=True)
    type = serializers.CharField(source='user.type', read_only=True)

    class Meta:
        model = Profile
        fields = ['user', 'username', 'first_name',
                  'last_name', 'file', 'location',
                  'tel', 'description', 'working_hours', 'type']


class BaseInfoSerializer(serializers.Serializer):
    """Serialize different counts of the whole web app"""
    review_count = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    business_profile_count = serializers.SerializerMethodField()
    offer_count = serializers.SerializerMethodField()

    def get_review_count(self, obj):
        """Counts the reviews amount"""
        return Review.objects.count()

    def get_average_rating(self, obj):
        """Counts the average rating of the reviews"""
        return (Review.objects.aggregate(Avg('rating'))['rating__avg'] or None)

    def get_business_profile_count(self, obj):
        """Counts the business user"""
        return CustomUser.objects.filter(type='business').count()

    def get_offer_count(self, obj):
        """Counts the offer amount"""
        return Offer.objects.count()

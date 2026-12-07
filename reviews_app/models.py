"""Review model for ratings customers give business users."""

from django.db import models

from auth_app.models import CustomUser


class Review(models.Model):
    """Stores a customer's rating and description for a business user."""

    business_user = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='review_received')
    reviewer = models.ForeignKey(
        CustomUser, on_delete=models.CASCADE, related_name='review_written')
    RATING_CHOICES = ((1, 1), (2, 2), (3, 3), (4, 4), (5, 5))
    rating = models.IntegerField(choices=RATING_CHOICES)
    description = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Returns a readable representation of the review."""
        return f"Review {self.pk} from {self.reviewer} for {self.business_user.username}"

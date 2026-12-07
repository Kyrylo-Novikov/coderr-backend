from django.urls import path

from .views import ReviewDetailView, ReviewView

urlpatterns = [
    path('reviews/', ReviewView.as_view(), name='reviews-list'),
    path('reviews/<int:id>/', ReviewDetailView.as_view(), name='reviews-detail')
]

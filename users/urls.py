from django.urls import path
from .views import (
    MeView, UserProfileView, UserSearchView, PrivacyToggleView,
    FollowersListView, FollowingListView,
)

urlpatterns = [
    path('me/', MeView.as_view()),
    path('search/', UserSearchView.as_view()),
    path('privacy/', PrivacyToggleView.as_view()),
    path('<str:username>/followers/', FollowersListView.as_view()),
    path('<str:username>/following/', FollowingListView.as_view()),
    path('<str:username>/', UserProfileView.as_view()),
]

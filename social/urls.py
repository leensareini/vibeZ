from django.urls import path
from .views import (
    CommentListCreateView, CommentDeleteView, LikeToggleView, FollowToggleView,
    StoryListCreateView, StoryDeleteView, StoryViewersView,
    NotificationListView, FollowRequestListView, FollowRequestActionView,
    ConversationListView, MessageListView,
)

urlpatterns = [
    path('<int:post_pk>/comments/', CommentListCreateView.as_view()),
    path('<int:post_pk>/comments/<int:pk>/', CommentDeleteView.as_view()),
    path('<int:post_pk>/like/', LikeToggleView.as_view()),
    path('follow/<str:username>/', FollowToggleView.as_view()),
    path('stories/', StoryListCreateView.as_view()),
    path('stories/<int:pk>/', StoryDeleteView.as_view()),
    path('stories/<int:pk>/viewers/', StoryViewersView.as_view()),
    path('notifications/', NotificationListView.as_view()),
    path('follow-requests/', FollowRequestListView.as_view()),
    path('follow-requests/<int:pk>/', FollowRequestActionView.as_view()),
    path('conversations/', ConversationListView.as_view()),
    path('conversations/<int:conversation_id>/messages/', MessageListView.as_view()),
]

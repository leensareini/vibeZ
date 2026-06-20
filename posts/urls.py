from django.urls import path
from .views import PostListCreateView, PostDetailView, BookmarkToggleView, ReactionView, BookmarkedPostsView

urlpatterns = [
    path('', PostListCreateView.as_view()),
    path('<int:pk>/', PostDetailView.as_view()),
    path('<int:pk>/bookmark/', BookmarkToggleView.as_view()),
    path('<int:pk>/reaction/', ReactionView.as_view()),
    path('bookmarked/', BookmarkedPostsView.as_view()),
]

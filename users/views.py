from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import User
from .serializers import UserProfileSerializer


class MeView(APIView):
    def get(self, request):
        user = request.firebase_user
        if not user:
            return Response({'error': 'Not authenticated'}, status=401)
        serializer = UserProfileSerializer(user, context={'request': request})
        return Response(serializer.data)

    def patch(self, request):
        user = request.firebase_user
        if not user:
            return Response({'error': 'Not authenticated'}, status=401)
        serializer = UserProfileSerializer(
            user, data=request.data, partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


class UserProfileView(APIView):
    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        serializer = UserProfileSerializer(user, context={'request': request})
        return Response(serializer.data)


class UserSearchView(APIView):
    def get(self, request):
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            query = request.query_params.get('q', '').strip()

            if query:
                users = User.objects.filter(
                    username__icontains=query
                ).exclude(firebase_uid=None)[:10]
            else:
                users = User.objects.exclude(
                    firebase_uid=None
                ).order_by('-date_joined')[:20]

            serializer = UserProfileSerializer(
                users, many=True, context={'request': request}
            )
            return Response(serializer.data)
        except Exception as e:
            print(f"Search error: {e}")
            return Response([], status=200)


class PrivacyToggleView(APIView):
    def post(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        user = request.firebase_user
        user.is_private = not user.is_private
        user.save()
        return Response({'is_private': user.is_private})


class FollowersListView(APIView):
    def get(self, request, username):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = get_object_or_404(User, username=username)
        from social.models import Follow
        followers = Follow.objects.filter(
            following=user
        ).select_related('follower')
        data = [{'username': f.follower.username}
                for f in followers]
        return Response(data)


class FollowingListView(APIView):
    def get(self, request, username):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user = get_object_or_404(User, username=username)
        from social.models import Follow
        following = Follow.objects.filter(
            follower=user
        ).select_related('following')
        data = [{'username': f.following.username}
                for f in following]
        return Response(data)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Post, Bookmark, Reaction
from .serializers import PostSerializer


class PostListCreateView(APIView):
    def get(self, request):
        posts = Post.objects.order_by('-created_at')
        serializer = PostSerializer(posts, many=True, context={'request': request})
        return Response(serializer.data)

    def post(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)

        content = (request.data.get('content') or '').strip()
        image = request.data.get('image')

        if not content and not image:
            return Response(
                {'error': 'Please add a photo or write something'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        post = Post.objects.create(author=request.firebase_user, content=content, image=image)
        serializer = PostSerializer(post, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PostDetailView(APIView):
    def get(self, request, pk):
        post = get_object_or_404(Post, pk=pk)
        serializer = PostSerializer(post, context={'request': request})
        return Response(serializer.data)

    def patch(self, request, pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        post = get_object_or_404(Post, pk=pk)
        if post.author != request.firebase_user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        serializer = PostSerializer(post, data=request.data, partial=True, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        post = get_object_or_404(Post, pk=pk)
        if post.author != request.firebase_user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class BookmarkToggleView(APIView):
    def post(self, request, pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        post = get_object_or_404(Post, pk=pk)
        bookmark, created = Bookmark.objects.get_or_create(
            user=request.firebase_user,
            post=post
        )
        if not created:
            bookmark.delete()
            bookmarked = False
        else:
            bookmarked = True
        return Response({'bookmarked': bookmarked})


class ReactionView(APIView):
    def post(self, request, pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        post = get_object_or_404(Post, pk=pk)
        reaction_type = request.data.get('reaction_type')
        valid_types = ['like', 'love', 'haha', 'wow', 'sad', 'angry']
        if reaction_type not in valid_types:
            return Response({'error': 'Invalid reaction'}, status=400)

        existing = Reaction.objects.filter(
            post=post,
            user=request.firebase_user
        ).first()

        if existing:
            if existing.reaction_type == reaction_type:
                existing.delete()
                reacted = False
                current_reaction = None
            else:
                existing.reaction_type = reaction_type
                existing.save()
                reacted = True
                current_reaction = reaction_type
        else:
            Reaction.objects.create(
                post=post,
                user=request.firebase_user,
                reaction_type=reaction_type
            )
            reacted = True
            current_reaction = reaction_type

        reactions_count = {}
        for rt in valid_types:
            count = Reaction.objects.filter(
                post=post,
                reaction_type=rt
            ).count()
            if count > 0:
                reactions_count[rt] = count

        return Response({
            'reacted': reacted,
            'current_reaction': current_reaction,
            'reactions_count': reactions_count
        })


class BookmarkedPostsView(APIView):
    def get(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        bookmarks = Bookmark.objects.filter(
            user=request.firebase_user
        ).select_related('post').order_by('-created_at')
        posts = [b.post for b in bookmarks]
        serializer = PostSerializer(
            posts, many=True, context={'request': request}
        )
        return Response(serializer.data)

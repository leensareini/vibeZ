from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from posts.models import Post
from .models import Comment, Like, Follow, Story, StoryView, Notification, FollowRequest, Conversation, Message
from .serializers import CommentSerializer


class CommentListCreateView(APIView):
    def get(self, request, post_pk):
        post = get_object_or_404(Post, pk=post_pk)
        comments = post.comments.order_by('created_at')
        serializer = CommentSerializer(comments, many=True, context={'request': request})
        return Response(serializer.data)

    def post(self, request, post_pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=status.HTTP_401_UNAUTHORIZED)
        post = get_object_or_404(Post, pk=post_pk)
        serializer = CommentSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save(post=post, author=request.firebase_user)
        if post.author != request.firebase_user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.firebase_user,
                notification_type='comment',
                post=post
            )
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CommentDeleteView(APIView):
    def delete(self, request, post_pk, pk):
        comment = get_object_or_404(Comment, pk=pk, post_id=post_pk)
        if not hasattr(request, 'firebase_user') or comment.author != request.firebase_user:
            return Response(status=status.HTTP_403_FORBIDDEN)
        comment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class LikeToggleView(APIView):
    def post(self, request, post_pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)

        post = get_object_or_404(Post, pk=post_pk)
        like, created = Like.objects.get_or_create(
            post=post,
            user=request.firebase_user
        )

        if not created:
            like.delete()
            liked = False
        else:
            liked = True
            if created and post.author != request.firebase_user:
                Notification.objects.create(
                    recipient=post.author,
                    sender=request.firebase_user,
                    notification_type='like',
                    post=post
                )

        likes_count = Like.objects.filter(post=post).count()
        return Response({'liked': liked, 'likes_count': likes_count})


class FollowToggleView(APIView):
    def post(self, request, username):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)

        from django.contrib.auth import get_user_model
        User = get_user_model()

        target_user = get_object_or_404(User, username=username)

        if target_user == request.firebase_user:
            return Response({'error': 'Cannot follow yourself'}, status=400)

        existing_follow = Follow.objects.filter(
            follower=request.firebase_user,
            following=target_user
        ).first()

        if existing_follow:
            existing_follow.delete()
            return Response({
                'status': 'unfollowed',
                'followers_count': target_user.followers.count(),
                'following_count': target_user.following.count()
            })

        if target_user.is_private:
            follow_request, created = FollowRequest.objects.get_or_create(
                from_user=request.firebase_user,
                to_user=target_user,
                defaults={'status': 'pending'}
            )
            if created:
                Notification.objects.create(
                    recipient=target_user,
                    sender=request.firebase_user,
                    notification_type='follow_request'
                )
            return Response({
                'status': 'requested',
                'followers_count': target_user.followers.count(),
                'following_count': target_user.following.count()
            })

        Follow.objects.create(
            follower=request.firebase_user,
            following=target_user
        )
        Notification.objects.create(
            recipient=target_user,
            sender=request.firebase_user,
            notification_type='follow'
        )
        return Response({
            'status': 'following',
            'followers_count': target_user.followers.count(),
            'following_count': target_user.following.count()
        })


class StoryListCreateView(APIView):
    def get(self, request):
        from django.utils import timezone
        stories = Story.objects.filter(
            expires_at__gt=timezone.now()
        ).order_by('-created_at')

        for story in stories:
            if request.firebase_user and story.author != request.firebase_user:
                StoryView.objects.get_or_create(
                    story=story,
                    viewer=request.firebase_user
                )

        data = [{
            'id': s.id,
            'author_username': s.author.username,
            'image_url': request.build_absolute_uri(s.image.url),
            'created_at': s.created_at,
            'expires_at': s.expires_at
        } for s in stories]
        return Response(data)

    def post(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        from django.utils import timezone
        from datetime import timedelta
        image = request.FILES.get('image')
        if not image:
            return Response({'error': 'Image required'}, status=400)
        story = Story.objects.create(
            author=request.firebase_user,
            image=image,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        return Response({
            'id': story.id,
            'author_username': story.author.username,
            'image_url': request.build_absolute_uri(story.image.url),
            'created_at': story.created_at,
            'expires_at': story.expires_at
        }, status=201)


class StoryDeleteView(APIView):
    def delete(self, request, pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        from .models import Story
        story = get_object_or_404(Story, pk=pk)
        if story.author != request.firebase_user:
            return Response(status=403)
        story.delete()
        return Response(status=204)


class StoryViewersView(APIView):
    def get(self, request, pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        from .models import Story
        story = get_object_or_404(
            Story, pk=pk, author=request.firebase_user
        )
        viewers = StoryView.objects.filter(
            story=story
        ).select_related('viewer').order_by('-viewed_at')
        data = [{
            'username': v.viewer.username,
            'viewed_at': v.viewed_at
        } for v in viewers]
        return Response({
            'views_count': len(data),
            'viewers': data
        })


class NotificationListView(APIView):
    def get(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        notifications = Notification.objects.filter(
            recipient=request.firebase_user
        ).select_related('sender', 'post')[:50]
        data = [{
            'id': n.id,
            'type': n.notification_type,
            'sender': n.sender.username,
            'post_id': n.post.id if n.post else None,
            'is_read': n.is_read,
            'created_at': n.created_at,
            'message': f"{n.sender.username} {dict(Notification.NOTIFICATION_TYPES)[n.notification_type]}"
        } for n in notifications]
        return Response(data)

    def patch(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        Notification.objects.filter(
            recipient=request.firebase_user,
            is_read=False
        ).update(is_read=True)
        return Response({'status': 'ok'})


class FollowRequestListView(APIView):
    def get(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        requests = FollowRequest.objects.filter(
            to_user=request.firebase_user,
            status='pending'
        ).select_related('from_user')
        data = [{
            'id': r.id,
            'from_user': r.from_user.username,
            'created_at': r.created_at
        } for r in requests]
        return Response(data)


class FollowRequestActionView(APIView):
    def post(self, request, pk):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        follow_request = get_object_or_404(
            FollowRequest, pk=pk, to_user=request.firebase_user
        )
        action = request.data.get('action')
        if action == 'accept':
            follow_request.status = 'accepted'
            follow_request.save()
            Follow.objects.get_or_create(
                follower=follow_request.from_user,
                following=request.firebase_user
            )
            Notification.objects.create(
                recipient=follow_request.from_user,
                sender=request.firebase_user,
                notification_type='follow_accept'
            )
        elif action == 'reject':
            follow_request.status = 'rejected'
            follow_request.save()
        return Response({'status': action + 'ed'})


class ConversationListView(APIView):
    def get(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        conversations = request.firebase_user.conversations.all()
        data = []
        for c in conversations:
            other = c.participants.exclude(
                id=request.firebase_user.id
            ).first()
            last_msg = c.messages.last()
            data.append({
                'id': c.id,
                'other_user': other.username if other else '',
                'last_message': last_msg.content if last_msg else '',
                'last_message_time': last_msg.created_at if last_msg else None,
                'unread_count': c.messages.filter(
                    is_read=False
                ).exclude(sender=request.firebase_user).count()
            })
        return Response(data)

    def post(self, request):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        from django.contrib.auth import get_user_model
        User = get_user_model()
        username = request.data.get('username')
        other_user = get_object_or_404(User, username=username)
        existing = Conversation.objects.filter(
            participants=request.firebase_user
        ).filter(participants=other_user).first()
        if existing:
            return Response({'id': existing.id})
        conversation = Conversation.objects.create()
        conversation.participants.add(
            request.firebase_user, other_user
        )
        return Response({'id': conversation.id}, status=201)


class MessageListView(APIView):
    def get(self, request, conversation_id):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        conversation = get_object_or_404(
            Conversation, pk=conversation_id,
            participants=request.firebase_user
        )
        conversation.messages.exclude(
            sender=request.firebase_user
        ).update(is_read=True)
        messages = conversation.messages.all()
        data = [{
            'id': m.id,
            'sender': m.sender.username,
            'content': m.content,
            'is_read': m.is_read,
            'created_at': m.created_at,
            'is_mine': m.sender == request.firebase_user
        } for m in messages]
        return Response(data)

    def post(self, request, conversation_id):
        if not hasattr(request, 'firebase_user') or not request.firebase_user:
            return Response({'error': 'Not authenticated'}, status=401)
        conversation = get_object_or_404(
            Conversation, pk=conversation_id,
            participants=request.firebase_user
        )
        content = request.data.get('content', '').strip()
        if not content:
            return Response({'error': 'Content required'}, status=400)
        message = Message.objects.create(
            conversation=conversation,
            sender=request.firebase_user,
            content=content
        )
        return Response({
            'id': message.id,
            'sender': message.sender.username,
            'content': message.content,
            'is_read': message.is_read,
            'created_at': message.created_at,
            'is_mine': True
        }, status=201)

from rest_framework import serializers
from .models import Post


class PostSerializer(serializers.ModelSerializer):
    author_username = serializers.CharField(source='author.username', read_only=True)
    image_url = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()
    reactions_count = serializers.SerializerMethodField()
    is_bookmarked = serializers.SerializerMethodField()
    user_reaction = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            'id', 'author', 'author_username',
            'content', 'image_url', 'likes_count',
            'reactions_count', 'is_bookmarked', 'user_reaction',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'author', 'author_username', 'created_at', 'updated_at']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_reactions_count(self, obj):
        counts = {}
        for rt in ['like', 'love', 'haha', 'wow', 'sad', 'angry']:
            count = obj.reactions.filter(reaction_type=rt).count()
            if count > 0:
                counts[rt] = count
        return counts

    def get_is_bookmarked(self, obj):
        request = self.context.get('request')
        if not request or not hasattr(request, 'firebase_user'):
            return False
        if not request.firebase_user:
            return False
        return obj.bookmarks.filter(user=request.firebase_user).exists()

    def get_user_reaction(self, obj):
        request = self.context.get('request')
        if not request or not hasattr(request, 'firebase_user'):
            return None
        if not request.firebase_user:
            return None
        reaction = obj.reactions.filter(user=request.firebase_user).first()
        return reaction.reaction_type if reaction else None

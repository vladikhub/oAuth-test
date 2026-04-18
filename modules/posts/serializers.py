from rest_framework import serializers

from modules.posts.models import Post, Comment


class PostSerializer(serializers.ModelSerializer):

    class Meta:
        model = Post
        fields = ["id", "title", "description", "author", "created_at", "likes_count", "comments_count"]
        read_only_fields = ("author", "created_at", "likes_count", "comments_count")


class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ["content"]


class RecoverAPIResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
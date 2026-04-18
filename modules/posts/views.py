from django.db import transaction
from django.db.models import F
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from modules.posts.models import Post, Like
from modules.posts.filters import PostFilter
from modules.posts.permissions import IsAuthorOrReadOnly
from modules.posts.serializers import PostSerializer, CommentSerializer, \
    RecoverAPIResponseSerializer

@extend_schema(tags=["Управление постами"])
class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    filter_backends = (DjangoFilterBackend, OrderingFilter)
    filterset_class = PostFilter

    ordering_fields = ["created_at", "title", "likes_count", "comments_count"]
    ordering = ["-created_at"]

    def get_permissions(self):
        if self.action in ["create", "like", "unlike", "comment"]:
            return [IsAuthenticated()]
        return [IsAuthorOrReadOnly()]


    def get_serializer_class(self, *args, **kwargs):
        if self.action == "like":
            return None
        if self.action == "comment":
            return CommentSerializer
        return PostSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)


    @transaction.atomic
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = Like.objects.get_or_create(
            user=request.user,
            post=post
        )
        if created:
            Post.objects.filter(pk=post.pk).update(likes_count=F("likes_count") + 1)
            return Response({"message": "Лайк успешно поставлен"}, status=status.HTTP_201_CREATED)

        rec_serializer = RecoverAPIResponseSerializer(
            {"detail": "Лайк текущим пользователем на данный пост уже создан"}
        )
        return Response(rec_serializer.data, status=status.HTTP_400_BAD_REQUEST)

    @transaction.atomic
    @action(detail=True, methods=["delete"], permission_classes=[IsAuthenticated])
    def unlike(self, request, pk=None):
        post = self.get_object()
        deleted, _ = Like.objects.filter(
            user=request.user,
            post=post
        ).delete()
        if deleted:
            Post.objects.filter(pk=post.pk).update(likes_count=F("likes_count") - 1)
            return Response({"message": "Лайк успешно удален"}, status=status.HTTP_200_OK)

        rec_serializer = RecoverAPIResponseSerializer(
            {"detail": "Лайк не найден"}
        )
        return Response(rec_serializer.data, status=status.HTTP_404_NOT_FOUND)

    @transaction.atomic
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def comment(self, request, pk=None):
        post = self.get_object()

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save(user=request.user, post=post)

        Post.objects.filter(pk=post.pk).update(comments_count=F("comments_count") + 1)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


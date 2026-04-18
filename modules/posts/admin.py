from django.contrib import admin

from modules.posts.models import Post, Like, Comment


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):

    list_display = ("title", "description", "created_at", "author")
    list_filter = ("created_at", "author")
    search_fields = ("title", )


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):

    readonly_fields = ("user", "post")
    list_filter = ("user", "post")
    search_fields = ("post__title", )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    fields = ("user", "post", "content")
    readonly_fields = ("user", "post")
    list_filter = ("user", "post")
    search_fields = ("post__title", )
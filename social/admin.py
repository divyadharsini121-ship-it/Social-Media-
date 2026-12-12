"""Django admin registrations for Pulse social models."""

from django.contrib import admin

from .models import Comment, Follow, Like, Post, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Admin configuration for user profiles."""

    list_display = ('user', 'created_at', 'followers_count', 'following_count')
    search_fields = ('user__username', 'user__email', 'bio')
    readonly_fields = ('created_at',)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Admin configuration for posts."""

    list_display = ('id', 'author', 'short_content', 'created_at', 'updated_at')
    list_filter = ('created_at',)
    search_fields = ('author__username', 'content')
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(description='Content')
    def short_content(self, obj):
        return obj.content[:60] + ('...' if len(obj.content) > 60 else '')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin configuration for comments."""

    list_display = ('id', 'post', 'author', 'short_body', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('author__username', 'body')
    readonly_fields = ('created_at',)

    @admin.display(description='Body')
    def short_body(self, obj):
        return obj.body[:50] + ('...' if len(obj.body) > 50 else '')


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    """Admin configuration for likes."""

    list_display = ('id', 'user', 'post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'post__content')
    readonly_fields = ('created_at',)


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    """Admin configuration for follow relationships."""

    list_display = ('id', 'follower', 'following', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('follower__username', 'following__username')
    readonly_fields = ('created_at',)

"""Database models for the Pulse social media application."""

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    """Stores public profile details and avatar for each user."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    bio = models.TextField(max_length=300, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} Profile'

    @property
    def followers_count(self):
        """Return how many users follow this user."""
        return self.user.followers.count()

    @property
    def following_count(self):
        """Return how many users this user follows."""
        return self.user.following.count()


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """Automatically create a Profile whenever a new User is created."""
    if created:
        Profile.objects.get_or_create(user=instance)


class Post(models.Model):
    """A user-authored post containing text and an optional image."""

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts',
    )
    content = models.TextField(max_length=1000)
    image = models.ImageField(upload_to='posts/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Post #{self.pk} by {self.author.username}'

    @property
    def likes_count(self):
        """Return total number of likes on this post."""
        return self.likes.count()

    @property
    def comments_count(self):
        """Return total number of comments on this post."""
        return self.comments.count()


class Comment(models.Model):
    """A reply written by a user on a specific post."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    body = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f'Comment by {self.author.username} on Post #{self.post_id}'


class Like(models.Model):
    """Tracks a unique like from a user on a post."""

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='likes',
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='likes',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_user_post_like',
            ),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username} likes Post #{self.post_id}'


class Follow(models.Model):
    """Directed follow relationship from one user to another."""

    follower = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='following',
    )
    following = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='followers',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['follower', 'following'],
                name='unique_follow',
            ),
            models.CheckConstraint(
                condition=~models.Q(follower=models.F('following')),
                name='prevent_self_follow',
            ),
        ]
        ordering = ['-created_at']

    def clean(self):
        """Ensure a user cannot follow themselves."""
        if (
            self.follower_id is not None
            and self.following_id is not None
            and self.follower_id == self.following_id
        ):
            raise ValidationError('Users cannot follow themselves.')

    def __str__(self):
        return f'{self.follower.username} follows {self.following.username}'

"""Views for the Pulse social media application."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import BooleanField, Count, Exists, OuterRef, Q, Value
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from .forms import CommentForm, LoginForm, PostForm, ProfileForm, RegisterForm
from .models import Comment, Follow, Like, Post, Profile


def _annotate_posts(queryset, user):
    """Attach author profile, counts, and is_liked flag to a Post queryset.

    Uses ``like_count`` and ``comment_count`` as annotation names so they do
    not collide with the read-only ``@property`` methods on ``Post``.
    """
    qs = queryset.select_related('author', 'author__profile').annotate(
        like_count=Count('likes', distinct=True),
        comment_count=Count('comments', distinct=True),
    )
    if user.is_authenticated:
        liked_subquery = Like.objects.filter(post=OuterRef('pk'), user=user)
        qs = qs.annotate(is_liked=Exists(liked_subquery))
    else:
        qs = qs.annotate(is_liked=Value(False, output_field=BooleanField()))
    return qs.order_by('-created_at')


def _annotate_users(queryset, current_user):
    """Attach profile, follower/post counts, and is_following flag to Users."""
    qs = queryset.select_related('profile').annotate(
        followers_count=Count('followers', distinct=True),
        posts_count=Count('posts', distinct=True),
    )
    if current_user.is_authenticated:
        following_subquery = Follow.objects.filter(
            follower=current_user,
            following=OuterRef('pk'),
        )
        qs = qs.annotate(is_following=Exists(following_subquery))
    else:
        qs = qs.annotate(is_following=Value(False, output_field=BooleanField()))
    return qs


def _build_post_detail_context(post, user, comment_form=None):
    """Build shared template context for post_detail and invalid comment POSTs."""
    comments = post.comments.select_related('author', 'author__profile').all()
    is_owner = user.is_authenticated and post.author_id == user.id
    is_edited = (
        post.updated_at is not None
        and post.created_at is not None
        and (post.updated_at - post.created_at).total_seconds() > 1
    )
    return {
        'post': post,
        'comments': comments,
        'comment_form': comment_form or CommentForm(),
        'is_owner': is_owner,
        'is_edited': is_edited,
    }


def register_view(request):
    """Register a new user account and log them in immediately."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Pulse, @{user.username}!')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'social/register.html', {
        'form': form,
        'auth_mode': 'register',
    })


def login_view(request):
    """Authenticate an existing user and redirect to a safe next URL or home."""
    if request.user.is_authenticated:
        return redirect('home')

    next_url = request.POST.get('next') or request.GET.get('next', '')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, @{user.username}.')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('home')
    else:
        form = LoginForm(request)

    return render(request, 'social/login.html', {
        'form': form,
        'next': next_url,
        'auth_mode': 'login',
    })


@login_required
@require_POST
def logout_view(request):
    """Log out the current user via POST only to prevent CSRF logout attacks."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


def home_view(request):
    """Render the personalized home feed for logged-in users or public landing."""
    if request.user.is_authenticated:
        if request.method == 'POST':
            form = PostForm(request.POST, request.FILES)
            if form.is_valid():
                post = form.save(commit=False)
                post.author = request.user
                post.save()
                messages.success(request, 'Your post has been published.')
                return redirect('home')
        else:
            form = PostForm()

        following_ids = list(
            Follow.objects.filter(follower=request.user).values_list(
                'following_id', flat=True
            )
        )
        feed_author_ids = following_ids + [request.user.id]
        posts = _annotate_posts(
            Post.objects.filter(author_id__in=feed_author_ids),
            request.user,
        )
        suggested_users = _annotate_users(
            User.objects.exclude(pk=request.user.pk).exclude(pk__in=following_ids),
            request.user,
        ).order_by('-followers_count', 'username')[:5]

        return render(request, 'social/home.html', {
            'posts': posts,
            'form': form,
            'suggested_users': suggested_users,
            'is_authenticated_feed': True,
        })

    if request.method == 'POST':
        return redirect('login')

    posts = _annotate_posts(Post.objects.all(), request.user)[:6]
    suggested_users = _annotate_users(User.objects.all(), request.user).order_by(
        '-followers_count', 'username'
    )[:4]

    return render(request, 'social/home.html', {
        'posts': posts,
        'suggested_users': suggested_users,
        'total_users': User.objects.count(),
        'total_posts': Post.objects.count(),
        'is_authenticated_feed': False,
    })


def explore_view(request):
    """Show all community posts and an active creators discovery strip."""
    posts = _annotate_posts(Post.objects.all(), request.user)
    creators = _annotate_users(User.objects.all(), request.user).order_by(
        '-posts_count', '-followers_count', 'username'
    )[:12]

    return render(request, 'social/explore.html', {
        'posts': posts,
        'creators': creators,
        'total_posts': posts.count(),
        'total_creators': User.objects.count(),
    })


def search_view(request):
    """Search users by username or bio via GET query parameter ``q``."""
    query = request.GET.get('q', '').strip()

    if query:
        results = _annotate_users(
            User.objects.filter(
                Q(username__icontains=query) | Q(profile__bio__icontains=query)
            ).distinct(),
            request.user,
        ).order_by('-followers_count', 'username')
        results_count = results.count()
        suggested_creators = User.objects.none()
    else:
        results = User.objects.none()
        results_count = 0
        base_users = (
            User.objects.exclude(pk=request.user.pk)
            if request.user.is_authenticated
            else User.objects.all()
        )
        suggested_creators = _annotate_users(base_users, request.user).order_by(
            '-followers_count', 'username'
        )[:6]

    return render(request, 'social/search.html', {
        'query': query,
        'results': results,
        'results_count': results_count,
        'suggested_creators': suggested_creators,
    })


def profile_view(request, username):
    """Display a user's public profile, follower stats, and authored posts."""
    target_user = get_object_or_404(
        User.objects.select_related('profile'),
        username=username,
    )
    profile, _ = Profile.objects.get_or_create(user=target_user)

    followers_count = target_user.followers.count()
    following_count = target_user.following.count()
    posts = _annotate_posts(Post.objects.filter(author=target_user), request.user)
    posts_count = posts.count()

    is_own_profile = request.user.is_authenticated and request.user == target_user
    is_following = (
        request.user.is_authenticated
        and not is_own_profile
        and Follow.objects.filter(
            follower=request.user,
            following=target_user,
        ).exists()
    )

    return render(request, 'social/profile.html', {
        'profile_user': target_user,
        'profile': profile,
        'followers_count': followers_count,
        'following_count': following_count,
        'posts_count': posts_count,
        'is_own_profile': is_own_profile,
        'is_following': is_following,
        'posts': posts,
    })


@login_required
def profile_edit_view(request):
    """Allow the authenticated user to edit only their own profile."""
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'social/profile_edit.html', {
        'form': form,
        'profile': profile,
    })


@login_required
def post_create_view(request):
    """Create a new post authored by the currently logged-in user."""
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Your post has been published.')
            return redirect('post_detail', pk=post.pk)
    else:
        form = PostForm()

    return render(request, 'social/post_form.html', {
        'form': form,
        'is_edit': False,
    })


def post_detail_view(request, pk):
    """Display a single post, its comment thread, and a comment form."""
    post = get_object_or_404(_annotate_posts(Post.objects.all(), request.user), pk=pk)
    context = _build_post_detail_context(post, request.user)
    return render(request, 'social/post_detail.html', context)


@login_required
def post_edit_view(request, pk):
    """Allow the post author to edit their post; forbid non-owners with 403."""
    post = get_object_or_404(
        Post.objects.select_related('author', 'author__profile'),
        pk=pk,
    )
    if post.author != request.user:
        return HttpResponseForbidden('You do not have permission to edit this post.')

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated.')
            return redirect('post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)

    return render(request, 'social/post_form.html', {
        'form': form,
        'post': post,
        'is_edit': True,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def post_delete_view(request, pk):
    """Confirm and delete a post owned by the current user; forbid others."""
    post = get_object_or_404(
        Post.objects.select_related('author', 'author__profile'),
        pk=pk,
    )
    if post.author != request.user:
        return HttpResponseForbidden('You do not have permission to delete this post.')

    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted.')
        return redirect('home')

    return render(request, 'social/post_confirm_delete.html', {
        'post': post,
    })


@login_required
@require_POST
def comment_create_view(request, pk):
    """Create a comment on a post via standard POST or AJAX request."""
    post = get_object_or_404(_annotate_posts(Post.objects.all(), request.user), pk=pk)
    form = CommentForm(request.POST)
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        if is_ajax:
            return JsonResponse({
                'id': comment.pk,
                'body': comment.body,
                'author': comment.author.username,
                'created_at': comment.created_at.isoformat(),
                'comments_count': post.comments.count(),
            }, status=201)
        messages.success(request, 'Comment posted.')
        return redirect('post_detail', pk=post.pk)

    if is_ajax:
        return JsonResponse({'errors': form.errors}, status=400)

    context = _build_post_detail_context(post, request.user, comment_form=form)
    return render(request, 'social/post_detail.html', context, status=400)


@login_required
@require_POST
def comment_delete_view(request, pk):
    """Delete a comment owned by the current user; forbid non-owners with 403."""
    comment = get_object_or_404(
        Comment.objects.select_related('post', 'author'),
        pk=pk,
    )
    if comment.author != request.user:
        return HttpResponseForbidden('You do not have permission to delete this comment.')

    post_pk = comment.post_id
    comment.delete()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'deleted': True,
            'comments_count': Comment.objects.filter(post_id=post_pk).count(),
        })

    messages.success(request, 'Comment deleted.')
    return redirect('post_detail', pk=post_pk)


@require_POST
def toggle_like_view(request, pk):
    """Toggle a like on a post for the authenticated user and return JSON."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Please log in to like posts.'}, status=401)

    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
        liked = False
    else:
        liked = True

    return JsonResponse({
        'liked': liked,
        'likes_count': post.likes.count(),
    })


@require_POST
def toggle_follow_view(request, username):
    """Toggle following another user for the authenticated user and return JSON."""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Please log in to follow users.'}, status=401)

    target_user = get_object_or_404(User, username=username)
    if target_user == request.user:
        return JsonResponse({'error': 'You cannot follow yourself.'}, status=400)

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=target_user,
    )
    if not created:
        follow.delete()
        following = False
    else:
        following = True

    return JsonResponse({
        'following': following,
        'followers_count': target_user.followers.count(),
        'following_count': target_user.following.count(),
    })

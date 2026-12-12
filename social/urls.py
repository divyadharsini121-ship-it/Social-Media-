"""URL routing for the Pulse social media application."""

from django.urls import path

from . import views

urlpatterns = [
    # Core feeds & discovery
    path('', views.home_view, name='home'),
    path('explore/', views.explore_view, name='explore'),
    path('search/', views.search_view, name='search'),

    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Profiles
    path('u/<str:username>/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),

    # Posts & comments
    path('posts/new/', views.post_create_view, name='post_create'),
    path('posts/<int:pk>/', views.post_detail_view, name='post_detail'),
    path('posts/<int:pk>/edit/', views.post_edit_view, name='post_edit'),
    path('posts/<int:pk>/delete/', views.post_delete_view, name='post_delete'),
    path('posts/<int:pk>/comment/', views.comment_create_view, name='comment_create'),
    path('comments/<int:pk>/delete/', views.comment_delete_view, name='comment_delete'),

    # JSON toggle APIs
    path('api/posts/<int:pk>/like/', views.toggle_like_view, name='toggle_like'),
    path('api/u/<str:username>/follow/', views.toggle_follow_view, name='toggle_follow'),
]

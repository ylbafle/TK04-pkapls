from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('penyedia/', views.penyedia_redirect, name='penyedia-dashboard'),  # Redirect ke dashboard
    path('penyedia/users/', views.penyedia_users, name='penyedia-users'),
    path('penyedia/users/<int:user_id>/edit/', views.penyedia_edit_user, name='penyedia-edit-user'),
    path('penyedia/orders/', views.penyedia_orders, name='penyedia-orders'),
    path('penyedia/ratings/', views.penyedia_ratings, name='penyedia-ratings'),
]
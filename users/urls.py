from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.BikerLoginView.as_view(), name='login'),
    path('logout/', views.BikerLogoutView.as_view(), name='logout'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/<str:username>/', views.profile_view, name='profile_view'),
    path('request-biker/', views.request_biker_role, name='request_biker'),

    # Panel admin del club
    path('admin-panel/users/', views.admin_users_list, name='admin_users'),
    path('admin-panel/users/<int:pk>/edit/', views.admin_user_edit, name='admin_user_edit'),
    path('admin-panel/users/<int:pk>/approve/', views.approve_biker, name='approve_biker'),
]

from django.urls import path
from . import views

urlpatterns = [
    path("me/", views.MeView.as_view(), name="me"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("password/", views.PasswordChangeView.as_view(), name="password_change"),
    path("", views.UserListView.as_view(), name="user_list"),
    path("create/", views.UserCreateView.as_view(), name="user_create"),
    path("login-logs/", views.LoginLogView.as_view(), name="login_logs"),
    path("<int:pk>/", views.UserDetailView.as_view(), name="user_detail"),
]

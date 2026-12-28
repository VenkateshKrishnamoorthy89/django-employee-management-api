
from django.urls import path

from rest_framework_simplejwt.views import (
    TokenRefreshView,
    TokenVerifyView
)

from .auth_views import (
    LoginView,
    CurrentUserView,
    LogoutView
)

app_name = "authentication"

urlpatterns = [

    path(
        "login/",
        LoginView.as_view(),
        name="login"
    ),

    path(
        "refresh/",
        TokenRefreshView.as_view(),
        name="refresh"
    ),

    path(
        "verify/",
        TokenVerifyView.as_view(),
        name="verify"
    ),

    path(
        "me/",
        CurrentUserView.as_view(),
        name="me"
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout"
    ),
]
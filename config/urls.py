
from django.contrib import admin
from django.urls import path, include

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView
)

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView
)



urlpatterns = [

    path("admin/", admin.site.urls),
    
        # API documentation

    path(
        "api/schema/",
        SpectacularAPIView.as_view(api_version="v1"),
        name="schema"
    ),

    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema",
        ),
        name="swagger-ui"
    ),

    path(
        "api/redoc/",
        SpectacularRedocView.as_view(
            url_name="schema",
        ),
        name="redoc"
    ),

    # Authentication endpoints

    path(
        "api/v1/auth/token/",
        TokenObtainPairView.as_view(),
        name="token_obtain_pair"
    ),

    path(
        "api/v1/auth/token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh"
    ),

    path(
        "api/v1/auth/token/verify/",
        TokenVerifyView.as_view(),
        name="token_verify"
    ),
    
    # path(
    #     "api/v1/auth/",
    #     include("employees.auth_urls")
    # ),
    
    # path(
    #     "api/v1/",
    #     include("employees.urls")
    # ), 
    
    path(
        "api/<str:version>/auth/",
        include("employees.auth_urls")
    ),

    path(
        "api/<str:version>/",
        include("employees.urls")
    ),
]

from rest_framework import status

from rest_framework.views import APIView

from rest_framework.response import Response

from rest_framework.permissions import (
    AllowAny,
    IsAuthenticated
)

from rest_framework_simplejwt.views import (
    TokenObtainPairView
)

from rest_framework_simplejwt.tokens import RefreshToken

from rest_framework_simplejwt.exceptions import TokenError

from rest_framework_simplejwt.settings import api_settings

from .auth_serializers import (
    CustomTokenObtainPairSerializer,
    CurrentUserSerializer,
    LogoutSerializer
)

class LoginView(TokenObtainPairView):

    serializer_class = CustomTokenObtainPairSerializer

    authentication_classes = []

    permission_classes = [AllowAny]
    

class CurrentUserView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):

        serializer = CurrentUserSerializer(
            request.user
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )
        

class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):

        serializer = LogoutSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        refresh_token = serializer.validated_data[
            "refresh"
        ]

        try:

            token = RefreshToken(refresh_token)

            token_user_id = token.get(
                api_settings.USER_ID_CLAIM
            )

            current_user_id = getattr(
                request.user,
                api_settings.USER_ID_FIELD
            )

            if str(token_user_id) != str(current_user_id):

                return Response(

                    {
                        "detail": (
                            "Refresh token does not "
                            "belong to the current user."
                        )
                    },

                    status=status.HTTP_403_FORBIDDEN
                )

            token.blacklist()

            return Response(

                {
                    "message": "Logged out successfully."
                },

                status=status.HTTP_200_OK
            )

        except TokenError:

            return Response(

                {
                    "detail": (
                        "Invalid, expired or "
                        "blacklisted refresh token."
                    )
                },

                status=status.HTTP_400_BAD_REQUEST
            )

from django.contrib.auth import get_user_model

from rest_framework import serializers

from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer
)

from common.roles import get_user_roles

User = get_user_model()

class CustomTokenObtainPairSerializer(
    TokenObtainPairSerializer
):

    @classmethod
    def get_token(cls, user):

        token = super().get_token(user)

        token["username"] = user.username

        token["roles"] = get_user_roles(user)

        return token

    def validate(self, attrs):

        data = super().validate(attrs)

        data["user"] = {

            "id": self.user.id,

            "username": self.user.username,

            "email": self.user.email,

            "roles": get_user_roles(self.user)
        }

        return data
    

class CurrentUserSerializer(serializers.ModelSerializer):

    roles = serializers.SerializerMethodField()

    employee_id = serializers.SerializerMethodField()

    class Meta:

        model = User

        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "roles",
            "employee_id"
        ]

        read_only_fields = fields

    def get_roles(self, obj):

        return get_user_roles(obj)

    def get_employee_id(self, obj):

        from .models import Employee

        return Employee.objects.filter(
            user_id=obj.id
        ).values_list(
            "id",
            flat=True
        ).first()
        
class LogoutSerializer(serializers.Serializer):
    
    refresh = serializers.CharField(
        write_only=True
    )
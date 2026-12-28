
from django.contrib.auth import get_user_model

from django.contrib.auth.models import Group

from django.core.management import call_command

from django.urls import reverse

from rest_framework import status

from rest_framework.test import APITestCase

from rest_framework_simplejwt.tokens import RefreshToken

from common.roles import Roles

from .helpers import api_reverse

User = get_user_model()

class AuthenticationTest(APITestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_roles")

        cls.user = User.objects.create_user(

            username="testemployee",

            email="employee@example.com",

            password="TestEmployee@123"
        )

        cls.user.groups.add(
            Group.objects.get(name=Roles.EMPLOYEE)
        )

    def login(self):

        return self.client.post(

            api_reverse("authentication:login"),

            {
                "username": "testemployee",
                "password": "TestEmployee@123"
            },

            format="json"
        )

    def authenticate(self):

        response = self.login()

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.client.credentials(

            HTTP_AUTHORIZATION=(
                f"Bearer {response.data['access']}"
            )
        )

        return response.data

    def test_valid_login(self):

        response = self.login()

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)

        self.assertIn("refresh", response.data)

        self.assertEqual(

            response.data["user"]["roles"],

            [Roles.EMPLOYEE]
        )

    def test_invalid_login(self):

        response = self.client.post(

            api_reverse("authentication:login"),

            {
                "username": "testemployee",
                "password": "incorrect-password"
            },

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_current_user_without_token(self):

        response = self.client.get(
            api_reverse("authentication:me")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_current_user_with_token(self):

        self.authenticate()

        response = self.client.get(
            api_reverse("authentication:me")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["username"],
            "testemployee"
        )

    def test_invalid_access_token(self):

        self.client.credentials(
            HTTP_AUTHORIZATION="Bearer invalid-token"
        )

        response = self.client.get(
            api_reverse("authentication:me")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_refresh_token(self):

        tokens = self.login().data

        response = self.client.post(

            api_reverse("authentication:refresh"),

            {
                "refresh": tokens["refresh"]
            },

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertIn("access", response.data)

        self.assertIn("refresh", response.data)

    def test_old_refresh_token_is_blacklisted(self):

        tokens = self.login().data

        url = api_reverse("authentication:refresh")

        response = self.client.post(

            url,

            {"refresh": tokens["refresh"]},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        response = self.client.post(

            url,

            {"refresh": tokens["refresh"]},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_logout(self):

        tokens = self.authenticate()

        response = self.client.post(

            api_reverse("authentication:logout"),

            {
                "refresh": tokens["refresh"]
            },

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.client.credentials()

        response = self.client.post(

            api_reverse("authentication:refresh"),

            {
                "refresh": tokens["refresh"]
            },

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_logout_without_refresh_token(self):

        self.authenticate()

        response = self.client.post(

            api_reverse("authentication:logout"),

            {},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_logout_with_another_users_token(self):

        self.authenticate()

        another_user = User.objects.create_user(
            username="anotheruser",
            password="AnotherUser@123"
        )

        another_refresh = str(
            RefreshToken.for_user(another_user)
        )

        response = self.client.post(

            api_reverse("authentication:logout"),

            {
                "refresh": another_refresh
            },

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_role_change_reflected_in_current_user(self):

        self.authenticate()

        self.user.groups.set([

            Group.objects.get(name=Roles.MANAGER)
        ])

        response = self.client.get(
            api_reverse("authentication:me")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            response.data["roles"],
            [Roles.MANAGER]
        )

    def test_inactive_user_cannot_access_api(self):

        self.authenticate()

        self.user.is_active = False

        self.user.save(update_fields=["is_active"])

        response = self.client.get(
            api_reverse("authentication:me")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )
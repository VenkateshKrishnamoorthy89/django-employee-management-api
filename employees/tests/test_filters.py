
from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management import call_command

from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from employees.models import Employee, Department
from employees.tests.helpers import api_reverse


User = get_user_model()


class EmployeeFilterTest(APITestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_roles")

        cls.admin_user = User.objects.create_user(
            username="filteradmin",
            password="TestAdmin@123"
        )

        cls.employee_user = User.objects.create_user(
            username="filteremployee",
            password="TestEmployee@123"
        )

        cls.admin_user.groups.add(
            Group.objects.get(name="Admin")
        )

        cls.employee_user.groups.add(
            Group.objects.get(name="Employee")
        )

        cls.it = Department.objects.create(
            name="IT",
            location="Toronto"
        )

        cls.hr = Department.objects.create(
            name="HR",
            location="Toronto"
        )

        cls.employee1 = Employee.objects.create(
            employee_code="EMP001",
            first_name="Ravi",
            last_name="Kumar",
            email="ravi@example.com",
            department=cls.it,
            salary=Decimal("85000.00"),
            date_joined=date(2024, 1, 10),
            is_active=True,
            user=cls.employee_user
        )

        cls.employee2 = Employee.objects.create(
            employee_code="EMP002",
            first_name="Priya",
            last_name="Sharma",
            email="priya@example.com",
            department=cls.hr,
            salary=Decimal("75000.00"),
            date_joined=date(2024, 2, 15),
            is_active=True
        )

        cls.employee3 = Employee.objects.create(
            employee_code="EMP003",
            first_name="Karthik",
            last_name="Raj",
            email="karthik@example.com",
            department=cls.it,
            salary=Decimal("125000.00"),
            date_joined=date(2024, 3, 20),
            is_active=False
        )

    def setUp(self):

        self.list_url = api_reverse(
            "employees:employee-list"
        )

        self.authenticate(self.admin_user)

    def authenticate(self, user):

        token = RefreshToken.for_user(user).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    def get_records(self, response):

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        return response.data["results"]

    # Test 1: Department filtering
    def test_filter_by_department(self):

        response = self.client.get(
            self.list_url,
            {"department": self.it.id}
        )

        records = self.get_records(response)

        self.assertEqual(len(records), 2)

        self.assertCountEqual(
            [record["employee_code"] for record in records],
            ["EMP001", "EMP003"]
        )

    # Test 2: Active employee filtering
    def test_filter_by_active_status(self):

        response = self.client.get(
            self.list_url,
            {"is_active": "true"}
        )

        records = self.get_records(response)

        self.assertEqual(len(records), 2)

        self.assertTrue(
            all(record["is_active"] for record in records)
        )

    # Test 3: Salary range filtering
    def test_filter_by_salary_range(self):

        response = self.client.get(
            self.list_url,
            {
                "min_salary": 80000,
                "max_salary": 100000
            }
        )

        records = self.get_records(response)

        self.assertEqual(len(records), 1)

        self.assertEqual(
            records[0]["employee_code"],
            "EMP001"
        )

    # Test 4: Searching
    def test_search_by_employee_name(self):

        response = self.client.get(
            self.list_url,
            {"search": "Ravi"}
        )

        records = self.get_records(response)

        self.assertEqual(len(records), 1)

        self.assertEqual(
            records[0]["employee_code"],
            "EMP001"
        )

    # Test 5: Salary ordering
    def test_order_by_salary_descending(self):

        response = self.client.get(
            self.list_url,
            {"ordering": "-salary"}
        )

        records = self.get_records(response)

        self.assertEqual(
            [record["employee_code"] for record in records],
            ["EMP003", "EMP001", "EMP002"]
        )

    # Test 6: Pagination
    def test_employee_pagination(self):

        for i in range(4, 13):

            Employee.objects.create(
                employee_code=f"EMP{i:03d}",
                first_name="Test",
                last_name=f"Employee{i}",
                email=f"employee{i}@example.com",
                department=self.it,
                salary=Decimal("60000.00"),
                date_joined=date(2024, 1, 1)
            )

        response = self.client.get(
            self.list_url,
            {"page": 1}
        )

        records = self.get_records(response)

        self.assertEqual(response.data["count"], 12)
        self.assertEqual(len(records), 10)
        self.assertIsNotNone(response.data["next"])
        self.assertIsNone(response.data["previous"])

        response = self.client.get(
            self.list_url,
            {"page": 2}
        )

        records = self.get_records(response)

        self.assertEqual(len(records), 2)
        self.assertIsNone(response.data["next"])
        self.assertIsNotNone(response.data["previous"])

    # Test 7: Global exception handling
    def test_deactivate_inactive_employee(self):

        url = api_reverse(
            "employees:employee-deactivate",
            pk=self.employee3.id
        )

        response = self.client.post(
            url,
            {},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_409_CONFLICT
        )

        self.assertEqual(
            response.data["error_code"],
            "EmployeeInactiveException"
        )

        self.assertEqual(
            response.data["status_code"],
            409
        )

    # Test 8: Filtering must preserve ownership
    def test_employee_filter_preserves_ownership(self):

        self.authenticate(self.employee_user)

        response = self.client.get(
            self.list_url,
            {
                "department": self.it.id,
                "min_salary": 50000,
                "ordering": "-salary"
            }
        )

        records = self.get_records(response)

        self.assertEqual(len(records), 1)

        self.assertEqual(
            records[0]["employee_code"],
            "EMP001"
        )

        # Attempt to filter for another department
        response = self.client.get(
            self.list_url,
            {"department": self.hr.id}
        )

        records = self.get_records(response)

        self.assertEqual(len(records), 0)

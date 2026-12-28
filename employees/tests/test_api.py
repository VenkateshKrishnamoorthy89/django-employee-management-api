
from datetime import date

from decimal import Decimal

from django.contrib.auth import get_user_model

from django.contrib.auth.models import Group

from django.core.management import call_command

from rest_framework import status

from rest_framework.test import APITestCase

from rest_framework_simplejwt.tokens import RefreshToken

from common.roles import Roles

from employees.models import Employee, Department

from .helpers import api_reverse

User = get_user_model()

class EmployeeAPITest(APITestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_roles")

        cls.admin = User.objects.create_user(
            username="testadmin"
        )

        cls.manager = User.objects.create_user(
            username="testmanager"
        )

        cls.employee_user = User.objects.create_user(
            username="testemployee"
        )

        cls.normal_user = User.objects.create_user(
            username="testnormal"
        )

        cls.admin.groups.add(
            Group.objects.get(name=Roles.ADMIN)
        )

        cls.manager.groups.add(
            Group.objects.get(name=Roles.MANAGER)
        )

        cls.employee_user.groups.add(
            Group.objects.get(name=Roles.EMPLOYEE)
        )

        cls.department = Department.objects.create(

            name="IT",

            location="Toronto"
        )

        cls.employee = Employee.objects.create(

            employee_code="EMP001",

            first_name="Ravi",

            last_name="Kumar",

            email="ravi@example.com",

            department=cls.department,

            salary=Decimal("85000.00"),

            date_joined=date(2025, 1, 1),

            user=cls.employee_user
        )

        cls.other_employee = Employee.objects.create(

            employee_code="EMP002",

            first_name="Priya",

            last_name="Sharma",

            email="priya@example.com",

            department=cls.department,

            salary=Decimal("90000.00"),

            date_joined=date(2025, 1, 1)
        )

    def authenticate(self, user):

        access_token = str(
            RefreshToken.for_user(user).access_token
        )

        self.client.credentials(

            HTTP_AUTHORIZATION=(
                f"Bearer {access_token}"
            )
        )

    def employee_list_url(self):

        return api_reverse(
            "employees:employee-list"
        )

    def employee_detail_url(self, employee):

        return api_reverse(

            "employees:employee-detail",

            pk=employee.id
        )

    def employee_payload(self):

        return {

            "employee_code": "EMP100",

            "first_name": "Arun",

            "last_name": "Kumar",

            "email": "arun@example.com",

            "department": self.department.id,

            "salary": "80000.00",

            "date_joined": "2025-06-01"
        }

    def extract_records(self, response):

        if isinstance(response.data, list):

            return response.data

        return response.data["results"]
    
    
    def test_anonymous_user_is_denied(self):

        response = self.client.get(
            self.employee_list_url()
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_user_without_role_is_denied(self):

        self.authenticate(self.normal_user)

        response = self.client.get(
            self.employee_list_url()
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_list_all_employees(self):

        self.authenticate(self.admin)

        response = self.client.get(
            self.employee_list_url()
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            len(self.extract_records(response)),
            2
        )

    def test_employee_can_list_only_own_record(self):

        self.authenticate(self.employee_user)

        response = self.client.get(
            self.employee_list_url()
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        records = self.extract_records(response)

        self.assertEqual(len(records), 1)

        self.assertEqual(
            records[0]["id"],
            self.employee.id
        )

    def test_employee_can_retrieve_own_record(self):

        self.authenticate(self.employee_user)

        response = self.client.get(
            self.employee_detail_url(self.employee)
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_employee_cannot_retrieve_other_record(self):

        self.authenticate(self.employee_user)

        response = self.client.get(
            self.employee_detail_url(
                self.other_employee
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
        
    
    def test_admin_can_create_employee(self):

        self.authenticate(self.admin)

        response = self.client.post(

            self.employee_list_url(),

            self.employee_payload(),

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

        self.assertTrue(

            Employee.objects.filter(
                employee_code="EMP100"
            ).exists()
        )

    def test_manager_can_create_employee(self):

        self.authenticate(self.manager)

        response = self.client.post(

            self.employee_list_url(),

            self.employee_payload(),

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    def test_employee_cannot_create_employee(self):

        self.authenticate(self.employee_user)

        response = self.client.post(

            self.employee_list_url(),

            self.employee_payload(),

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
        
    
    def test_manager_can_update_employee_name(self):

        self.authenticate(self.manager)

        response = self.client.patch(

            self.employee_detail_url(self.employee),

            {"first_name": "Raj"},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.first_name,
            "Raj"
        )

    def test_manager_cannot_update_salary(self):

        self.authenticate(self.manager)

        response = self.client.patch(

            self.employee_detail_url(self.employee),

            {"salary": "95000.00"},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.salary,
            Decimal("85000.00")
        )

    def test_employee_cannot_update_own_record(self):

        self.authenticate(self.employee_user)

        response = self.client.patch(

            self.employee_detail_url(self.employee),

            {"first_name": "Raj"},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
        
    
    def test_admin_can_increase_salary(self):

        self.authenticate(self.admin)

        response = self.client.post(

            api_reverse(
                "employees:employee-increase-salary",
                pk=self.employee.id
            ),

            {"percentage": 10},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.salary,
            Decimal("93500.00")
        )

    def test_manager_cannot_increase_salary(self):

        self.authenticate(self.manager)

        response = self.client.post(

            api_reverse(
                "employees:employee-increase-salary",
                pk=self.employee.id
            ),

            {"percentage": 10},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_deactivate_employee(self):

        self.authenticate(self.admin)

        response = self.client.post(

            api_reverse(
                "employees:employee-deactivate",
                pk=self.employee.id
            ),

            {},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.employee.refresh_from_db()

        self.assertFalse(
            self.employee.is_active
        )

    def test_manager_can_view_statistics(self):

        self.authenticate(self.manager)

        response = self.client.get(

            api_reverse(
                "employees:employee-statistics"
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_employee_cannot_view_statistics(self):

        self.authenticate(self.employee_user)

        response = self.client.get(

            api_reverse(
                "employees:employee-statistics"
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
        
    
    def test_admin_can_delete_employee(self):

        self.authenticate(self.admin)

        response = self.client.delete(

            self.employee_detail_url(
                self.other_employee
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(

            Employee.objects.filter(
                pk=self.other_employee.id
            ).exists()
        )

    def test_manager_cannot_delete_employee(self):

        self.authenticate(self.manager)

        response = self.client.delete(

            self.employee_detail_url(
                self.other_employee
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

        self.assertTrue(

            Employee.objects.filter(
                pk=self.other_employee.id
            ).exists()
        )

    def test_unsupported_api_version(self):

        self.authenticate(self.admin)

        response = self.client.get(

            api_reverse(
                "employees:employee-list",
                version="v2"
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )
        

class DepartmentAPITest(APITestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_roles")

        cls.admin = User.objects.create_user(
            username="departmentadmin"
        )

        cls.manager = User.objects.create_user(
            username="departmentmanager"
        )

        cls.employee = User.objects.create_user(
            username="departmentemployee"
        )

        cls.admin.groups.add(
            Group.objects.get(name=Roles.ADMIN)
        )

        cls.manager.groups.add(
            Group.objects.get(name=Roles.MANAGER)
        )

        cls.employee.groups.add(
            Group.objects.get(name=Roles.EMPLOYEE)
        )

        cls.department = Department.objects.create(

            name="IT",

            location="Toronto"
        )

    def authenticate(self, user):

        token = str(
            RefreshToken.for_user(user).access_token
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    def test_admin_can_create_department(self):

        self.authenticate(self.admin)

        response = self.client.post(

            api_reverse(
                "employees:department-list"
            ),

            {
                "name": "Finance",
                "location": "Toronto"
            },

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    def test_manager_cannot_create_department(self):

        self.authenticate(self.manager)

        response = self.client.post(

            api_reverse(
                "employees:department-list"
            ),

            {
                "name": "Finance",
                "location": "Toronto"
            },

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_employee_can_list_departments(self):

        self.authenticate(self.employee)

        response = self.client.get(

            api_reverse(
                "employees:department-list"
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_admin_can_update_department(self):

        self.authenticate(self.admin)

        response = self.client.patch(

            api_reverse(
                "employees:department-detail",
                pk=self.department.id
            ),

            {"location": "Vancouver"},

            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.department.refresh_from_db()

        self.assertEqual(
            self.department.location,
            "Vancouver"
        )

    def test_manager_cannot_delete_department(self):

        self.authenticate(self.manager)

        response = self.client.delete(

            api_reverse(
                "employees:department-detail",
                pk=self.department.id
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_delete_department(self):

        self.authenticate(self.admin)

        response = self.client.delete(

            api_reverse(
                "employees:department-detail",
                pk=self.department.id
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT
        )

        self.assertFalse(

            Department.objects.filter(
                pk=self.department.id
            ).exists()
        )
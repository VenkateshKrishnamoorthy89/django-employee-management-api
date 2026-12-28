
from datetime import date

from decimal import Decimal

from types import SimpleNamespace

from django.contrib.auth import get_user_model

from django.contrib.auth.models import Group, AnonymousUser

from django.core.management import call_command

from django.test import TestCase

from employees.models import Employee, Department

from employees.permissions import (
    EmployeePermission,
    DepartmentPermission,
    IsApplicationAdmin
)

from employees.access import restrict_employee_queryset

from common.roles import Roles

User = get_user_model()

class PermissionTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        call_command("setup_roles")

        cls.admin = User.objects.create_user(
            username="adminuser"
        )

        cls.manager = User.objects.create_user(
            username="manageruser"
        )

        cls.employee_user = User.objects.create_user(
            username="employeeuser"
        )

        cls.normal_user = User.objects.create_user(
            username="normaluser"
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

    def check_permission(self, user, action):

        request = SimpleNamespace(user=user)

        view = SimpleNamespace(action=action)

        return EmployeePermission().has_permission(
            request,
            view
        )

    def test_admin_can_delete_employee(self):

        self.assertTrue(
            self.check_permission(
                self.admin,
                "destroy"
            )
        )

    def test_manager_cannot_delete_employee(self):

        self.assertFalse(
            self.check_permission(
                self.manager,
                "destroy"
            )
        )

    def test_manager_can_create_employee(self):

        self.assertTrue(
            self.check_permission(
                self.manager,
                "create"
            )
        )

    def test_employee_cannot_create_employee(self):

        self.assertFalse(
            self.check_permission(
                self.employee_user,
                "create"
            )
        )

    def test_manager_cannot_increase_salary(self):

        self.assertFalse(
            self.check_permission(
                self.manager,
                "increase_salary"
            )
        )

    def test_admin_can_increase_salary(self):

        self.assertTrue(
            self.check_permission(
                self.admin,
                "increase_salary"
            )
        )

    def test_employee_can_view_own_record(self):

        request = SimpleNamespace(
            user=self.employee_user
        )

        view = SimpleNamespace(
            action="retrieve"
        )

        result = EmployeePermission().has_object_permission(

            request,

            view,

            self.employee
        )

        self.assertTrue(result)

    def test_employee_cannot_view_other_record(self):

        request = SimpleNamespace(
            user=self.employee_user
        )

        view = SimpleNamespace(
            action="retrieve"
        )

        result = EmployeePermission().has_object_permission(

            request,

            view,

            self.other_employee
        )

        self.assertFalse(result)

    def test_user_without_role_is_denied(self):

        self.assertFalse(
            self.check_permission(
                self.normal_user,
                "list"
            )
        )

    def test_anonymous_user_is_denied(self):

        self.assertFalse(
            self.check_permission(
                AnonymousUser(),
                "list"
            )
        )

    def test_unknown_action_is_denied(self):

        self.assertFalse(
            self.check_permission(
                self.admin,
                "unknown_action"
            )
        )

    def test_employee_queryset_restriction(self):

        queryset = restrict_employee_queryset(

            self.employee_user,

            Employee.objects.all()
        )

        self.assertEqual(
            queryset.count(),
            1
        )

        self.assertEqual(
            queryset.first().id,
            self.employee.id
        )

    def test_manager_can_view_all_employees(self):

        queryset = restrict_employee_queryset(

            self.manager,

            Employee.objects.all()
        )

        self.assertEqual(
            queryset.count(),
            2
        )

    def test_unassigned_user_queryset_is_empty(self):

        queryset = restrict_employee_queryset(

            self.normal_user,

            Employee.objects.all()
        )

        self.assertEqual(
            queryset.count(),
            0
        )

    def test_manager_cannot_create_department(self):

        request = SimpleNamespace(
            user=self.manager
        )

        view = SimpleNamespace(
            action="create"
        )

        self.assertFalse(

            DepartmentPermission().has_permission(
                request,
                view
            )
        )

    def test_employee_can_view_departments(self):

        request = SimpleNamespace(
            user=self.employee_user
        )

        view = SimpleNamespace(
            action="list"
        )

        self.assertTrue(

            DepartmentPermission().has_permission(
                request,
                view
            )
        )

    def test_admin_only_permission(self):

        permission = IsApplicationAdmin()

        self.assertTrue(

            permission.has_permission(

                SimpleNamespace(user=self.admin),

                None
            )
        )

        self.assertFalse(

            permission.has_permission(

                SimpleNamespace(user=self.manager),

                None
            )
        )

    def test_staff_user_is_not_application_admin(self):

        self.normal_user.is_staff = True

        self.assertFalse(
            self.check_permission(
                self.normal_user,
                "destroy"
            )
        )

    def test_superuser_has_admin_permissions(self):

        self.normal_user.is_superuser = True

        self.assertTrue(
            self.check_permission(
                self.normal_user,
                "destroy"
            )
        )
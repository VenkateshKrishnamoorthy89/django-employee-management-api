
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

from django.test import TestCase, SimpleTestCase

from employees.models import Employee, Department

from employees.repositories import EmployeeRepository

from employees.services import EmployeeService

from common.exceptions import (
    EmployeeNotFoundException,
    DuplicateEmployeeException,
    InvalidSalaryException,
    InvalidOperationException,
    EmployeeInactiveException
)

class EmployeeServiceUnitTest(SimpleTestCase):

    def setUp(self):

        self.repository = Mock(
            spec=EmployeeRepository
        )

        self.service = EmployeeService(
            repository=self.repository
        )

    def test_get_employee_by_id(self):

        employee = Mock(spec=Employee)

        employee.id = 1

        self.repository.get_by_id.return_value = employee

        result = self.service.get_employee_by_id(1)

        self.assertEqual(result.id, 1)

        self.repository.get_by_id.assert_called_once_with(1)

    def test_employee_not_found(self):

        self.repository.get_by_id.return_value = None

        with self.assertRaises(
            EmployeeNotFoundException
        ):

            self.service.get_employee_by_id(999)

    def test_valid_salary(self):

        result = self.service.validate_salary(
            "85000.00"
        )

        self.assertEqual(
            result,
            Decimal("85000.00")
        )

    def test_invalid_salary(self):

        with self.assertRaises(
            InvalidSalaryException
        ):

            self.service.validate_salary("20000")

    def test_non_numeric_salary(self):

        with self.assertRaises(
            InvalidSalaryException
        ):

            self.service.validate_salary("invalid")

    def test_non_finite_salary(self):

        with self.assertRaises(
            InvalidSalaryException
        ):

            self.service.validate_salary("NaN")

class EmployeeServiceIntegrationTest(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.department = Department.objects.create(
            name="IT",
            location="Toronto"
        )

        cls.employee = Employee.objects.create(

            employee_code="TEST001",

            first_name="Ravi",

            last_name="Kumar",

            email="ravi.test@example.com",

            department=cls.department,

            salary=Decimal("80000.00"),

            date_joined=date(2025, 1, 1)
        )

    def setUp(self):

        self.service = EmployeeService()

    def test_create_employee(self):

        employee = self.service.create_employee(

            employee_code="TEST002",

            first_name="Priya",

            last_name="Sharma",

            email="priya.test@example.com",

            department=self.department,

            salary=Decimal("75000.00"),

            date_joined=date(2025, 2, 1)
        )

        self.assertIsNotNone(employee.id)

        self.assertEqual(Employee.objects.count(), 2)

    def test_duplicate_employee(self):

        with self.assertRaises(
            DuplicateEmployeeException
        ):

            self.service.create_employee(

                employee_code="TEST001",

                first_name="Another",

                last_name="Employee",

                email="another@example.com",

                department=self.department,

                salary=Decimal("75000.00"),

                date_joined=date(2025, 2, 1)
            )

        self.assertEqual(Employee.objects.count(), 1)

    def test_increase_salary(self):

        result = self.service.increase_salary(
            self.employee.id,
            Decimal("10")
        )

        self.assertEqual(
            result["new_salary"],
            Decimal("88000.00")
        )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.salary,
            Decimal("88000.00")
        )

    def test_invalid_percentage(self):

        with self.assertRaises(
            InvalidOperationException
        ):

            self.service.increase_salary(
                self.employee.id,
                Decimal("150")
            )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.salary,
            Decimal("80000.00")
        )

    def test_deactivate_employee(self):

        self.service.deactivate_employee(
            self.employee.id
        )

        self.employee.refresh_from_db()

        self.assertFalse(
            self.employee.is_active
        )

    def test_deactivate_employee_twice(self):

        self.service.deactivate_employee(
            self.employee.id
        )

        with self.assertRaises(
            EmployeeInactiveException
        ):

            self.service.deactivate_employee(
                self.employee.id
            )

    def test_inactive_employee_salary_increment(self):

        self.service.deactivate_employee(
            self.employee.id
        )

        with self.assertRaises(
            EmployeeInactiveException
        ):

            self.service.increase_salary(
                self.employee.id,
                Decimal("10")
            )

    def test_restricted_salary_update(self):

        with self.assertRaises(
            InvalidOperationException
        ):

            self.service.update_employee(
                self.employee.id,
                salary=Decimal("200000.00")
            )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.salary,
            Decimal("80000.00")
        )

    def test_update_employee(self):

        self.service.update_employee(
            self.employee.id,
            first_name="Ramesh"
        )

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.first_name,
            "Ramesh"
        )

    def test_delete_employee(self):

        self.service.delete_employee(
            self.employee.id
        )

        self.assertFalse(
            Employee.objects.filter(
                id=self.employee.id
            ).exists()
        )
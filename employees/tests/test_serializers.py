
from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from employees.models import Department, Employee

from employees.serializers import (
    DepartmentSerializer,
    EmployeeReadSerializer,
    EmployeeCreateSerializer,
    EmployeeUpdateSerializer,
    SalaryIncrementSerializer,
    SalaryIncrementResponseSerializer,
    EmployeeStatisticsSerializer
)

from employees.services import EmployeeService

from common.exceptions import InvalidSalaryException

class EmployeeSerializerTest(TestCase):

    @classmethod
    def setUpTestData(cls):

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

            salary=Decimal("95000.00"),

            date_joined=date(2024, 1, 10)
        )

    def setUp(self):

        self.valid_data = {

            "employee_code": "EMP002",

            "first_name": "Priya",

            "last_name": "Sharma",

            "email": "priya@example.com",

            "department": self.department.id,

            "salary": "75000.00",

            "date_joined": "2025-01-01"
        }

    def test_read_serializer(self):

        serializer = EmployeeReadSerializer(
            self.employee
        )

        self.assertEqual(
            serializer.data["full_name"],
            "Ravi Kumar"
        )

        self.assertEqual(
            serializer.data["department"]["name"],
            "IT"
        )

        self.assertEqual(
            serializer.data["salary"],
            "95000.00"
        )

    def test_valid_employee_creation(self):

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors
        )

        employee = serializer.save()

        self.assertIsNotNone(employee.id)

        self.assertEqual(
            employee.employee_code,
            "EMP002"
        )

    def test_invalid_email(self):

        self.valid_data["email"] = "invalid-email"

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "email",
            serializer.errors
        )

    def test_invalid_employee_code(self):

        self.valid_data["employee_code"] = "ABC002"

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "employee_code",
            serializer.errors
        )

    def test_employee_code_normalization(self):

        self.valid_data["employee_code"] = "emp002"

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors
        )

        self.assertEqual(
            serializer.validated_data["employee_code"],
            "EMP002"
        )

    def test_duplicate_employee_code(self):

        self.valid_data["employee_code"] = "EMP001"

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "employee_code",
            serializer.errors
        )

    def test_duplicate_email(self):

        self.valid_data["email"] = "ravi@example.com"

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "email",
            serializer.errors
        )

    def test_minimum_salary(self):

        self.valid_data["salary"] = "20000.00"

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "salary",
            serializer.errors
        )

    def test_it_department_salary(self):

        self.valid_data["salary"] = "40000.00"

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "salary",
            serializer.errors
        )

    def test_future_joining_date(self):

        future_date = (
            timezone.localdate() + timedelta(days=1)
        )

        self.valid_data["date_joined"] = (
            future_date.isoformat()
        )

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "date_joined",
            serializer.errors
        )

    def test_invalid_department(self):

        self.valid_data["department"] = 999999

        serializer = EmployeeCreateSerializer(
            data=self.valid_data
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "department",
            serializer.errors
        )

    def test_partial_update(self):

        serializer = EmployeeUpdateSerializer(

            self.employee,

            data={"first_name": "Ramesh"},

            partial=True
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors
        )

        serializer.save()

        self.employee.refresh_from_db()

        self.assertEqual(
            self.employee.first_name,
            "Ramesh"
        )

    def test_restricted_salary_update(self):

        serializer = EmployeeUpdateSerializer(

            self.employee,

            data={"salary": "200000.00"},

            partial=True
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "salary",
            serializer.errors
        )

    def test_restricted_user_update(self):

        serializer = EmployeeUpdateSerializer(

            self.employee,

            data={"user": 1},

            partial=True
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "user",
            serializer.errors
        )

    def test_restricted_active_status_update(self):

        serializer = EmployeeUpdateSerializer(

            self.employee,

            data={"is_active": False},

            partial=True
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "is_active",
            serializer.errors
        )

    def test_valid_salary_increment(self):

        serializer = SalaryIncrementSerializer(
            data={"percentage": "10.00"}
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors
        )

        self.assertEqual(

            serializer.validated_data["percentage"],

            Decimal("10.00")
        )

    def test_invalid_salary_increment(self):

        serializer = SalaryIncrementSerializer(
            data={"percentage": "150.00"}
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "percentage",
            serializer.errors
        )

    def test_zero_salary_increment(self):

        serializer = SalaryIncrementSerializer(
            data={"percentage": "0.00"}
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "percentage",
            serializer.errors
        )

    def test_salary_increment_response(self):

        service = EmployeeService()

        result = service.increase_salary(
            self.employee.id,
            Decimal("10.00")
        )

        serializer = SalaryIncrementResponseSerializer(
            result
        )

        self.assertEqual(
            serializer.data["old_salary"],
            "95000.00"
        )

        self.assertEqual(
            serializer.data["new_salary"],
            "104500.00"
        )

    def test_employee_statistics(self):

        service = EmployeeService()

        statistics = service.get_statistics()

        statistics["department_statistics"] = list(
            service.get_department_statistics()
        )

        serializer = EmployeeStatisticsSerializer(
            statistics
        )

        self.assertEqual(
            serializer.data["total_employees"],
            1
        )

        self.assertEqual(
            serializer.data["average_salary"],
            "95000.00"
        )

        self.assertEqual(
            serializer.data[
                "department_statistics"
            ][0]["department_name"],
            "IT"
        )

    def test_service_enforces_it_salary_rule(self):

        service = EmployeeService()

        with self.assertRaises(
            InvalidSalaryException
        ):

            service.create_employee(

                employee_code="EMP003",

                first_name="Test",

                last_name="Employee",

                email="test@example.com",

                department=self.department,

                salary=Decimal("40000.00"),

                date_joined=date(2025, 1, 1)
            )

class DepartmentSerializerTest(TestCase):

    def test_create_department(self):

        serializer = DepartmentSerializer(

            data={
                "name": "Finance",
                "location": "Toronto"
            }
        )

        self.assertTrue(
            serializer.is_valid(),
            serializer.errors
        )

        department = serializer.save()

        self.assertEqual(
            department.name,
            "Finance"
        )

    def test_invalid_department_name(self):

        serializer = DepartmentSerializer(

            data={
                "name": "A",
                "location": "Toronto"
            }
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "name",
            serializer.errors
        )

    def test_invalid_location(self):

        serializer = DepartmentSerializer(

            data={
                "name": "Finance",
                "location": "T"
            }
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn(
            "location",
            serializer.errors
        )
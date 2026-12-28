
from decimal import (
    Decimal,
    InvalidOperation,
    ROUND_HALF_UP
)

from django.db import transaction
from django.db.models.deletion import ProtectedError

from .repositories import (
    EmployeeRepository,
    DepartmentRepository
)

from common.exceptions import (
    EmployeeNotFoundException,
    DepartmentNotFoundException,
    DuplicateEmployeeException,
    DuplicateDepartmentException,
    InvalidSalaryException,
    InvalidOperationException,
    EmployeeInactiveException,
    DepartmentInUseException
)

class EmployeeService:

    MIN_SALARY = Decimal("30000.00")

    MAX_SALARY = Decimal("9999999999.99")

    CREATE_FIELDS = {
        "employee_code",
        "first_name",
        "last_name",
        "email",
        "department",
        "salary",
        "date_joined"
    }

    UPDATE_FIELDS = {
        "first_name",
        "last_name",
        "email",
        "department",
        "date_joined"
    }

    def __init__(self, repository=None):

        self.repository = (
            repository
            if repository is not None
            else EmployeeRepository()
        )

    def get_all_employees(self):

        return self.repository.get_all()

    def get_employee_by_id(self, employee_id):

        employee = self.repository.get_by_id(
            employee_id
        )

        if employee is None:

            raise EmployeeNotFoundException(
                f"Employee with ID {employee_id} not found."
            )

        return employee

    def get_employee_by_code(self, employee_code):

        employee = self.repository.get_by_code(
            employee_code
        )

        if employee is None:

            raise EmployeeNotFoundException(
                f"Employee {employee_code} not found."
            )

        return employee

    def get_active_employees(self):

        return self.repository.get_active_employees()

    def get_employees_by_department(self, department_id):

        return self.repository.get_by_department(
            department_id
        )

    def get_high_salary_employees(self, min_salary):

        return self.repository.get_high_salary_employees(
            min_salary
        )

    def validate_salary(self, salary):

        try:

            salary = Decimal(str(salary))

            if not salary.is_finite():

                raise InvalidSalaryException(
                    "Salary must be a finite number."
                )

            if salary < self.MIN_SALARY:

                raise InvalidSalaryException(
                    "Salary must be at least 30000."
                )

            if salary > self.MAX_SALARY:

                raise InvalidSalaryException(
                    "Salary exceeds the supported limit."
                )

            rounded_salary = salary.quantize(
                Decimal("0.01")
            )

            if salary != rounded_salary:

                raise InvalidSalaryException(
                    "Salary cannot exceed two decimal places."
                )

        except (InvalidOperation, ValueError, TypeError):

            raise InvalidSalaryException(
                "Salary must be a valid decimal number."
            )

        return rounded_salary

    @transaction.atomic
    def create_employee(self, **data):

        if set(data) - self.CREATE_FIELDS:

            raise InvalidOperationException(
                "Unsupported employee creation fields."
            )

        if self.CREATE_FIELDS - set(data):

            raise InvalidOperationException(
                "Required employee fields are missing."
            )

        if self.repository.get_by_code(
            data["employee_code"]
        ) is not None:

            raise DuplicateEmployeeException(
                "Employee code already exists."
            )

        if self.repository.get_by_email(
            data["email"]
        ) is not None:

            raise DuplicateEmployeeException(
                "Employee email already exists."
            )

        data["salary"] = self.validate_salary(
                data["salary"]
                )

        self.validate_department_salary(
            data["department"],
            data["salary"]
        )

        return self.repository.create(**data)

    @transaction.atomic
    def update_employee(self, employee_id, **data):

        if set(data) - self.UPDATE_FIELDS:

            raise InvalidOperationException(
                "One or more fields cannot be updated."
            )

        employee = self.repository.get_for_update(
            employee_id
        )

        if employee is None:

            raise EmployeeNotFoundException()

        if "email" in data:

            existing = self.repository.get_by_email(
                data["email"]
            )

            if (
                existing is not None
                and existing.id != employee.id
            ):

                raise DuplicateEmployeeException(
                    "Employee email already exists."
                )

        department = data.get(
            "department",
            employee.department
        )

        self.validate_department_salary(
            department,
            employee.salary
        )
        
        return self.repository.update(
            employee,
            **data
        )

    @transaction.atomic
    def delete_employee(self, employee_id):

        employee = self.repository.get_for_update(
            employee_id
        )

        if employee is None:

            raise EmployeeNotFoundException()

        self.repository.delete(employee)

    @transaction.atomic
    def increase_salary(self, employee_id, percentage):

        try:

            percentage = Decimal(str(percentage))

            if not percentage.is_finite():

                raise InvalidOperationException(
                    "Percentage must be a finite number."
                )

            if percentage <= 0 or percentage > 100:

                raise InvalidOperationException(
                    "Percentage must be greater than 0 "
                    "and no greater than 100."
                )

        except (InvalidOperation, ValueError, TypeError):

            raise InvalidOperationException(
                "Percentage must be a valid number."
            )

        employee = self.repository.get_for_update(
            employee_id
        )

        if employee is None:

            raise EmployeeNotFoundException()

        if not employee.is_active:

            raise EmployeeInactiveException(
                "Cannot increase salary of an inactive employee."
            )

        old_salary = employee.salary

        increment = (
            old_salary * percentage / Decimal("100")
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        new_salary = self.validate_salary(
            old_salary + increment
        )
        
        self.validate_department_salary(
                employee.department,
                new_salary
        )

        self.repository.update(
            employee,
            salary=new_salary
        )

        return {

            "employee_id": employee.id,

            "employee_code": employee.employee_code,

            "old_salary": old_salary,

            "percentage": percentage,

            "increment_amount": increment,

            "new_salary": new_salary
        }

    @transaction.atomic
    def deactivate_employee(self, employee_id):

        employee = self.repository.get_for_update(
            employee_id
        )

        if employee is None:

            raise EmployeeNotFoundException()

        if not employee.is_active:

            raise EmployeeInactiveException(
                "Employee is already inactive."
            )

        return self.repository.update(
            employee,
            is_active=False
        )

    def get_statistics(self):

        return self.repository.get_statistics()

    def get_department_statistics(self):

        return self.repository.get_department_statistics()
    
    def validate_department_salary(
    self,department,salary
    ):

        if (
        department.name.casefold() == "it"
        and salary < Decimal("50000.00")
        ):

         raise InvalidSalaryException(
            "IT employees must earn "
            "at least 50000."
        )
    

class DepartmentService:

    def __init__(self, repository=None):

        self.repository = (
            repository
            if repository is not None
            else DepartmentRepository()
        )

    def get_all_departments(self):

        return self.repository.get_all()

    def get_department_by_id(self, department_id):

        department = self.repository.get_by_id(
            department_id
        )

        if department is None:

            raise DepartmentNotFoundException(
                f"Department {department_id} not found."
            )

        return department

    @transaction.atomic
    def create_department(self, **data):

        if set(data) != {"name", "location"}:

            raise InvalidOperationException(
                "Department name and location are required."
            )

        if self.repository.get_by_name(
            data["name"]
        ) is not None:

            raise DuplicateDepartmentException(
                "Department name already exists."
            )

        return self.repository.create(**data)

    @transaction.atomic
    def update_department(self, department_id, **data):

        if set(data) - {"name", "location"}:

            raise InvalidOperationException(
                "Unsupported department update fields."
            )

        department = self.get_department_by_id(
            department_id
        )

        if "name" in data:

            existing = self.repository.get_by_name(
                data["name"]
            )

            if (
                existing is not None
                and existing.id != department.id
            ):

                raise DuplicateDepartmentException(
                    "Department name already exists."
                )

        return self.repository.update(
            department,
            **data
        )

    @transaction.atomic
    def delete_department(self, department_id):

        department = self.get_department_by_id(
            department_id
        )

        try:

            self.repository.delete(department)

        except ProtectedError as exc:

            raise DepartmentInUseException() from exc
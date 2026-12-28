
from django.db.models import (
    Count,
    Avg,
    Sum,
    Min,
    Max
)

from .models import Employee, Department

class EmployeeRepository:

    def get_all(self):

        return Employee.objects.select_related(
            "department"
        ).order_by("id")

    def get_by_id(self, employee_id):

        return self.get_all().filter(
            id=employee_id
        ).first()

    def get_by_code(self, employee_code):

        return self.get_all().filter(
            employee_code=employee_code
        ).first()

    def get_by_email(self, email):

        return self.get_all().filter(
            email=email
        ).first()

    def get_by_user(self, user):

        return self.get_all().filter(
            user=user
        ).first()

    def get_active_employees(self):

        return self.get_all().filter(
            is_active=True
        )

    def get_by_department(self, department_id):

        return self.get_all().filter(
            department_id=department_id
        )

    def get_high_salary_employees(self, min_salary):

        return self.get_all().filter(
            salary__gte=min_salary
        )

    def create(self, **data):

        return Employee.objects.create(**data)

    def update(self, employee, **data):

        for field, value in data.items():

            setattr(employee, field, value)

        employee.save()

        return employee

    def delete(self, employee):

        employee.delete()

    def get_for_update(self, employee_id):

        return Employee.objects.select_for_update().filter(
            id=employee_id
        ).first()

    def get_statistics(self):

        return Employee.objects.aggregate(

            total_employees=Count("id"),

            average_salary=Avg("salary"),

            total_salary=Sum("salary"),

            minimum_salary=Min("salary"),

            maximum_salary=Max("salary")
        )

    def get_department_statistics(self):

        return Employee.objects.values(
            "department_id",
            "department__name"
        ).annotate(

            employee_count=Count("id"),

            average_salary=Avg("salary"),

            total_salary=Sum("salary")

        ).order_by("department__name")

class DepartmentRepository:

    def get_all(self):

        return Department.objects.all().order_by(
            "name"
        )

    def get_by_id(self, department_id):

        return Department.objects.filter(
            id=department_id
        ).first()

    def get_by_name(self, name):

        return Department.objects.filter(
            name=name
        ).first()

    def create(self, **data):

        return Department.objects.create(**data)

    def update(self, department, **data):

        for field, value in data.items():

            setattr(department, field, value)

        department.save()

        return department

    def delete(self, department):

        department.delete()
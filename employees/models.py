
from decimal import Decimal

from django.conf import settings
from django.db import models

from django.core.validators import MinValueValidator

class Department(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    location = models.CharField(
        max_length=150
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        ordering = ["name"]

    def __str__(self):

        return self.name

class Employee(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee"
    )

    employee_code = models.CharField(
        max_length=20,
        unique=True
    )

    first_name = models.CharField(
        max_length=100
    )

    last_name = models.CharField(
        max_length=100
    )

    email = models.EmailField(
        unique=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="employees"
    )

    salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(
                Decimal("30000.00")
            )
        ]
    )

    date_joined = models.DateField()

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:

        ordering = ["id"]

        indexes = [

            models.Index(
                fields=["salary"],
                name="emp_salary_idx"
            ),

            models.Index(
                fields=["department", "is_active"],
                name="emp_dept_active_idx"
            ),

            models.Index(
                fields=["date_joined"],
                name="emp_joined_idx"
            ),
        ]

        constraints = [

            models.CheckConstraint(
                condition=models.Q(
                    salary__gte=Decimal("30000.00")
                ),
                name="emp_min_salary"
            ),
        ]

    @property
    def full_name(self):

        return f"{self.first_name} {self.last_name}"

    def __str__(self):

        return (
            f"{self.employee_code} - "
            f"{self.full_name}"
        )
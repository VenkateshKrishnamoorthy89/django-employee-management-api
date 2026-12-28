
from datetime import date
from decimal import Decimal

from django.utils import timezone

from rest_framework import serializers

from .models import Department, Employee

from .services import EmployeeService, DepartmentService


class DepartmentSerializer(serializers.ModelSerializer):

    class Meta:

        model = Department

        fields = [
            "id",
            "name",
            "location",
            "created_at"
        ]

        read_only_fields = [
            "id",
            "created_at"
        ]

    def validate_name(self, value):

        value = value.strip()

        if len(value) < 2:

            raise serializers.ValidationError(
                "Department name must contain "
                "at least 2 characters."
            )

        return value

    def validate_location(self, value):

        value = value.strip()

        if len(value) < 2:

            raise serializers.ValidationError(
                "Location must contain "
                "at least 2 characters."
            )

        return value

    def create(self, validated_data):

        service = DepartmentService()

        return service.create_department(
            **validated_data
        )

    def update(self, instance, validated_data):

        service = DepartmentService()

        return service.update_department(
            instance.id,
            **validated_data
        )


class EmployeeReadSerializer(serializers.ModelSerializer):

    department = DepartmentSerializer(
        read_only=True
    )

    full_name = serializers.CharField(
        read_only=True
    )

    employment_duration = serializers.SerializerMethodField()

    class Meta:

        model = Employee

        fields = [
            "id",
            "employee_code",
            "first_name",
            "last_name",
            "full_name",
            "email",
            "department",
            "salary",
            "date_joined",
            "employment_duration",
            "is_active",
            "created_at",
            "updated_at"
        ]

        read_only_fields = fields

    def get_employment_duration(self, obj):

        today = timezone.localdate()

        years = today.year - obj.date_joined.year

        if (
            today.month,
            today.day
        ) < (
            obj.date_joined.month,
            obj.date_joined.day
        ):

            years -= 1

        return max(years, 0)


class EmployeeListSerializer(serializers.ModelSerializer):
    
    class Meta:

        model = Employee

        fields = [
            "id",
            "employee_code",
            "first_name",
            "last_name",
            "email",
            "department",
            "is_active"
        ]

        read_only_fields = fields
        
class EmployeeDetailSerializer(EmployeeReadSerializer):
    
    pass   

class EmployeeCreateSerializer(serializers.ModelSerializer):

    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all()
    )

    class Meta:

        model = Employee

        fields = [
            "employee_code",
            "first_name",
            "last_name",
            "email",
            "department",
            "salary",
            "date_joined"
        ]

    def validate_employee_code(self, value):

        value = value.strip().upper()

        if not value.startswith("EMP"):

            raise serializers.ValidationError(
                "Employee code must start with EMP."
            )

        suffix = value[3:]

        if not suffix or not suffix.isascii() or not suffix.isdigit():

            raise serializers.ValidationError(
                "Employee code must contain EMP "
                "followed by digits."
            )

        if Employee.objects.filter(
            employee_code=value
        ).exists():

            raise serializers.ValidationError(
                "Employee code already exists."
            )

        return value

    def validate_first_name(self, value):

        value = value.strip()

        if len(value) < 2:

            raise serializers.ValidationError(
                "First name must contain "
                "at least 2 characters."
            )

        return value

    def validate_last_name(self, value):

        value = value.strip()

        if len(value) < 2:

            raise serializers.ValidationError(
                "Last name must contain "
                "at least 2 characters."
            )

        return value

    def validate_salary(self, value):

        if value < Decimal("30000.00"):

            raise serializers.ValidationError(
                "Salary must be at least 30000."
            )

        return value

    def validate_date_joined(self, value):

        if value > timezone.localdate():

            raise serializers.ValidationError(
                "Joining date cannot be in the future."
            )

        return value

    def validate(self, attrs):

        department = attrs["department"]

        salary = attrs["salary"]

        if (
            department.name.casefold() == "it"
            and salary < Decimal("50000.00")
        ):

            raise serializers.ValidationError({

                "salary": (
                    "IT employees must earn "
                    "at least 50000."
                )
            })

        return attrs

    def create(self, validated_data):

        service = EmployeeService()

        return service.create_employee(
            **validated_data
        )
        

class EmployeeUpdateSerializer(serializers.ModelSerializer):

    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all()
    )

    class Meta:

        model = Employee

        fields = [
            "first_name",
            "last_name",
            "email",
            "department",
            "date_joined"
        ]

    def to_internal_value(self, data):

        unsupported_fields = (
            set(data.keys()) - set(self.fields.keys())
        )

        if unsupported_fields:

            raise serializers.ValidationError({

                field: "This field cannot be updated."

                for field in sorted(unsupported_fields)
            })

        return super().to_internal_value(data)

    def validate_first_name(self, value):

        value = value.strip()

        if len(value) < 2:

            raise serializers.ValidationError(
                "First name must contain "
                "at least 2 characters."
            )

        return value

    def validate_last_name(self, value):

        value = value.strip()

        if len(value) < 2:

            raise serializers.ValidationError(
                "Last name must contain "
                "at least 2 characters."
            )

        return value

    def validate_date_joined(self, value):

        if value > timezone.localdate():

            raise serializers.ValidationError(
                "Joining date cannot be in the future."
            )

        return value

    def validate(self, attrs):

        department = attrs.get(
            "department",
            self.instance.department
        )

        salary = self.instance.salary

        if (
            department.name.casefold() == "it"
            and salary < Decimal("50000.00")
        ):

            raise serializers.ValidationError({

                "department": (
                    "Employee salary does not meet "
                    "the IT department minimum."
                )
            })

        return attrs

    def update(self, instance, validated_data):

        service = EmployeeService()

        return service.update_employee(
            instance.id,
            **validated_data
        )
        

class SalaryIncrementSerializer(serializers.Serializer):

    percentage = serializers.DecimalField(

        max_digits=5,

        decimal_places=2,

        min_value=Decimal("0.01"),

        max_value=Decimal("100.00")
    )
    

class SalaryIncrementResponseSerializer(serializers.Serializer):

    employee_id = serializers.IntegerField()

    employee_code = serializers.CharField()

    old_salary = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    percentage = serializers.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    increment_amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    new_salary = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    

class DepartmentStatisticsSerializer(serializers.Serializer):

    department_id = serializers.IntegerField()

    department_name = serializers.CharField(
        source="department__name"
    )

    employee_count = serializers.IntegerField()

    average_salary = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    total_salary = serializers.DecimalField(
        max_digits=20,
        decimal_places=2
    )
    

class EmployeeStatisticsSerializer(serializers.Serializer):

    total_employees = serializers.IntegerField()

    average_salary = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        allow_null=True
    )

    total_salary = serializers.DecimalField(
        max_digits=20,
        decimal_places=2,
        allow_null=True
    )

    minimum_salary = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        allow_null=True
    )

    maximum_salary = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        allow_null=True
    )

    department_statistics = DepartmentStatisticsSerializer(
        many=True
    )
import django_filters

from .models import Employee


class EmployeeFilter(django_filters.FilterSet):

    min_salary = django_filters.NumberFilter(
        field_name="salary",
        lookup_expr="gte"
    )

    max_salary = django_filters.NumberFilter(
        field_name="salary",
        lookup_expr="lte"
    )

    department_name = django_filters.CharFilter(
        field_name="department__name",
        lookup_expr="iexact"
    )

    joined_after = django_filters.DateFilter(
        field_name="date_joined",
        lookup_expr="gte"
    )

    joined_before = django_filters.DateFilter(
        field_name="date_joined",
        lookup_expr="lte"
    )

    class Meta:
        model = Employee

        fields = [
            "department",
            "is_active"
        ]
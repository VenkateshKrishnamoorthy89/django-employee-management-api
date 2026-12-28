
from django.contrib import admin

from .models import Department, Employee

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "location",
        "created_at"
    )

    search_fields = (
        "name",
        "location"
    )

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):

    list_display = (
        "employee_code",
        "first_name",
        "last_name",
        "department",
        "salary",
        "is_active"
    )

    list_filter = (
        "department",
        "is_active",
        "date_joined"
    )

    search_fields = (
        "employee_code",
        "first_name",
        "last_name",
        "email"
    )

    readonly_fields = (
        "created_at",
        "updated_at"
    )

    list_select_related = (
        "department",
    )

    ordering = ("id",)
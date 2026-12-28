
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.db import transaction

from common.roles import Roles

class Command(BaseCommand):

    help = "Create application roles and assign permissions."

    @transaction.atomic
    def handle(self, *args, **options):

        employee_permissions = Permission.objects.filter(
            content_type__app_label="employees",
            content_type__model="employee"
        )

        department_permissions = Permission.objects.filter(
            content_type__app_label="employees",
            content_type__model="department"
        )

        admin_group, _ = Group.objects.get_or_create(
            name=Roles.ADMIN
        )

        manager_group, _ = Group.objects.get_or_create(
            name=Roles.MANAGER
        )

        employee_group, _ = Group.objects.get_or_create(
            name=Roles.EMPLOYEE
        )

        admin_group.permissions.set(

            employee_permissions |
            department_permissions
        )

        manager_group.permissions.set(

            employee_permissions.filter(
                codename__in=[
                    "view_employee",
                    "add_employee",
                    "change_employee"
                ]
            ) |

            department_permissions.filter(
                codename="view_department"
            )
        )

        employee_group.permissions.set(

            employee_permissions.filter(
                codename="view_employee"
            ) |

            department_permissions.filter(
                codename="view_department"
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Admin role configured successfully."
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Manager role configured successfully."
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Employee role configured successfully."
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                "All application roles are ready."
            )
        )
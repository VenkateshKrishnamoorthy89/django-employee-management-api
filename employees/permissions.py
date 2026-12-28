
from rest_framework.permissions import BasePermission

from common.roles import Roles, has_role

class EmployeePermission(BasePermission):

    message = (
        "You do not have permission to perform "
        "this employee operation."
    )

    ACTION_ROLES = {

        "list": (
            Roles.ADMIN,
            Roles.MANAGER,
            Roles.EMPLOYEE
        ),

        "retrieve": (
            Roles.ADMIN,
            Roles.MANAGER,
            Roles.EMPLOYEE
        ),

        "create": (
            Roles.ADMIN,
            Roles.MANAGER
        ),

        "update": (
            Roles.ADMIN,
            Roles.MANAGER
        ),

        "partial_update": (
            Roles.ADMIN,
            Roles.MANAGER
        ),

        "destroy": (
            Roles.ADMIN,
        ),

        "increase_salary": (
            Roles.ADMIN,
        ),

        "deactivate": (
            Roles.ADMIN,
        ),

        "statistics": (
            Roles.ADMIN,
            Roles.MANAGER
        ),
    }

    def has_permission(self, request, view):

        action = getattr(view, "action", None)

        allowed_roles = self.ACTION_ROLES.get(
            action,
            ()
        )

        return has_role(
            request.user,
            *allowed_roles
        )

    def has_object_permission(
        self,
        request,
        view,
        obj
    ):

        if not self.has_permission(request, view):

            return False

        if has_role(
            request.user,
            Roles.ADMIN,
            Roles.MANAGER
        ):

            return True

        if (
            view.action == "retrieve"
            and has_role(
                request.user,
                Roles.EMPLOYEE
            )
        ):

            return obj.user_id == request.user.id

        return False
    

class DepartmentPermission(BasePermission):

    message = (
        "You do not have permission to perform "
        "this department operation."
    )

    ACTION_ROLES = {

        "list": (
            Roles.ADMIN,
            Roles.MANAGER,
            Roles.EMPLOYEE
        ),

        "retrieve": (
            Roles.ADMIN,
            Roles.MANAGER,
            Roles.EMPLOYEE
        ),

        "create": (
            Roles.ADMIN,
        ),

        "update": (
            Roles.ADMIN,
        ),

        "partial_update": (
            Roles.ADMIN,
        ),

        "destroy": (
            Roles.ADMIN,
        ),
    }

    def has_permission(self, request, view):

        action = getattr(view, "action", None)

        allowed_roles = self.ACTION_ROLES.get(
            action,
            ()
        )

        return has_role(
            request.user,
            *allowed_roles
        )

    def has_object_permission(
        self,
        request,
        view,
        obj
    ):

        return self.has_permission(request, view)
    

class IsApplicationAdmin(BasePermission):
    
    message = "Administrator access is required."

    def has_permission(self, request, view):

        return has_role(
            request.user,
            Roles.ADMIN
        )


from common.roles import Roles, has_role

def restrict_employee_queryset(user, queryset):

    if has_role(
        user,
        Roles.ADMIN,
        Roles.MANAGER
    ):

        return queryset

    if has_role(
        user,
        Roles.EMPLOYEE
    ):

        return queryset.filter(
            user_id=user.id
        )

    return queryset.none()
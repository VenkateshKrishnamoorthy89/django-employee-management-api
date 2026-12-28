
class Roles:

    ADMIN = "Admin"

    MANAGER = "Manager"

    EMPLOYEE = "Employee"

    ALL = (
        ADMIN,
        MANAGER,
        EMPLOYEE
    )

def get_user_roles(user):

    if not user.is_authenticated or not user.is_active:

        return []

    roles = set(
        user.groups.filter(
            name__in=Roles.ALL
        ).values_list(
            "name",
            flat=True
        )
    )

    if user.is_superuser:

        roles.add(Roles.ADMIN)

    return sorted(roles)

def has_role(user, *allowed_roles):

    if not user.is_authenticated or not user.is_active:

        return False

    user_roles = get_user_roles(user)

    return bool(
        set(user_roles).intersection(allowed_roles)
    )

def is_admin(user):

    return has_role(user, Roles.ADMIN)

def is_manager(user):

    return has_role(user, Roles.MANAGER)

def is_employee(user):

    return has_role(user, Roles.EMPLOYEE)
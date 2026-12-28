from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler, set_rollback

from .exceptions import (
    BusinessException,
    EmployeeNotFoundException,
    DepartmentNotFoundException,
    DuplicateEmployeeException,
    DuplicateDepartmentException,
    InvalidSalaryException,
    InvalidOperationException,
    EmployeeInactiveException,
    DepartmentInUseException
)


EXCEPTION_STATUS_MAPPING = {
    EmployeeNotFoundException:
        status.HTTP_404_NOT_FOUND,

    DepartmentNotFoundException:
        status.HTTP_404_NOT_FOUND,

    DuplicateEmployeeException:
        status.HTTP_409_CONFLICT,

    DuplicateDepartmentException:
        status.HTTP_409_CONFLICT,

    InvalidSalaryException:
        status.HTTP_400_BAD_REQUEST,

    InvalidOperationException:
        status.HTTP_400_BAD_REQUEST,

    EmployeeInactiveException:
        status.HTTP_409_CONFLICT,

    DepartmentInUseException:
        status.HTTP_409_CONFLICT
}


def custom_exception_handler(exc, context):

    # Handle our custom business exceptions
    if isinstance(exc, BusinessException):

        status_code = EXCEPTION_STATUS_MAPPING.get(
            type(exc),
            status.HTTP_400_BAD_REQUEST
        )

        set_rollback()

        return Response(
            {
                "detail": str(exc),
                "error_code": type(exc).__name__,
                "status_code": status_code
            },
            status=status_code
        )

    # Preserve DRF's default exception handling
    return exception_handler(exc, context)
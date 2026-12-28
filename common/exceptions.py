
class BusinessException(Exception):

    default_message = "A business operation failed."

    def __init__(self, message=None):

        self.message = message or self.default_message

        super().__init__(self.message)

class EmployeeNotFoundException(BusinessException):

    default_message = "Employee not found."

class DepartmentNotFoundException(BusinessException):

    default_message = "Department not found."

class DuplicateEmployeeException(BusinessException):

    default_message = "Employee already exists."

class DuplicateDepartmentException(BusinessException):

    default_message = "Department already exists."

class InvalidSalaryException(BusinessException):

    default_message = "Invalid employee salary."

class InvalidOperationException(BusinessException):

    default_message = "Operation is not permitted."

class EmployeeInactiveException(BusinessException):

    default_message = "Employee is inactive."

class DepartmentInUseException(BusinessException):

    default_message = (
        "Department cannot be deleted because "
        "employees are associated with it."
    )
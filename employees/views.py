from rest_framework import viewsets, status

from rest_framework.decorators import action

from rest_framework.response import Response

from rest_framework.permissions import IsAuthenticated

from rest_framework.exceptions import PermissionDenied

from .models import Employee, Department

from .services import EmployeeService, DepartmentService

from .serializers import (
    EmployeeListSerializer,
    EmployeeDetailSerializer,
    EmployeeCreateSerializer,
    EmployeeUpdateSerializer,
    DepartmentSerializer,
    SalaryIncrementSerializer,
    SalaryIncrementResponseSerializer,
    EmployeeStatisticsSerializer
)

from .permissions import (
    EmployeePermission,
    DepartmentPermission
)

from .access import restrict_employee_queryset

from common.roles import Roles, has_role

from .filters import EmployeeFilter


class EmployeeViewSet(viewsets.ModelViewSet):

    queryset = Employee.objects.all()

    serializer_class = EmployeeDetailSerializer

    permission_classes = [
        IsAuthenticated,
        EmployeePermission
    ]
    
    filterset_class = EmployeeFilter

    search_fields = [
    "employee_code",
    "first_name",
    "last_name",
    "email",
    "department__name"
    ]

    ordering_fields = [
        "id",
        "employee_code",
        "first_name",
        "last_name",
        "salary",
        "date_joined"
    ]

    ordering = ["id"]

    def get_queryset(self):

        queryset = EmployeeService().get_all_employees()

        return restrict_employee_queryset(
            self.request.user,
            queryset
        )

    def get_serializer_class(self):

        serializer_mapping = {

            "list": EmployeeListSerializer,

            "retrieve": EmployeeDetailSerializer,

            "create": EmployeeCreateSerializer,

            "update": EmployeeUpdateSerializer,

            "partial_update": EmployeeUpdateSerializer,

            "increase_salary": SalaryIncrementSerializer
        }

        return serializer_mapping.get(
            self.action,
            EmployeeDetailSerializer
        )
        
    
    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        employee = EmployeeService().create_employee(
            **serializer.validated_data
        )

        response_serializer = EmployeeDetailSerializer(
            employee,
            context=self.get_serializer_context()
        )

        headers = self.get_success_headers(
            response_serializer.data
        )

        return Response(

            response_serializer.data,

            status=status.HTTP_201_CREATED,

            headers=headers
        )
        
    
    def update(self, request, *args, **kwargs):

        partial = kwargs.pop(
            "partial",
            False
        )

        employee = self.get_object()

        if not has_role(request.user, Roles.ADMIN):

            restricted_fields = {
                "salary",
                "is_active",
                "user"
            }

            attempted_fields = (
                restricted_fields.intersection(
                    request.data.keys()
                )
            )

            if attempted_fields:

                raise PermissionDenied(
                    "You cannot modify these fields: "
                    + ", ".join(sorted(attempted_fields))
                )

        if "user" in request.data:

            raise PermissionDenied(
                "User associations must be managed "
                "through an authorized administrative process."
            )

        serializer = self.get_serializer(

            employee,

            data=request.data,

            partial=partial
        )

        serializer.is_valid(
            raise_exception=True
        )

        updated_employee = (
            EmployeeService().update_employee(

                employee.id,

                **serializer.validated_data
            )
        )

        response_serializer = EmployeeDetailSerializer(

            updated_employee,

            context=self.get_serializer_context()
        )

        return Response(

            response_serializer.data,

            status=status.HTTP_200_OK
        )
        
    def partial_update(self, request, *args, **kwargs):
    
        kwargs["partial"] = True

        return self.update(
            request,
            *args,
            **kwargs
        )


    
    def destroy(self, request, *args, **kwargs):
        employee = self.get_object()
        EmployeeService().delete_employee(employee.id)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=True,
        methods=["post"],
        url_path="increase-salary"
    )
    def increase_salary(
        self,
        request,
        pk=None, *args, **kwargs
    ):

        employee = self.get_object()

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        result = (
            EmployeeService().increase_salary(

                employee.id,

                serializer.validated_data["percentage"]
            )
        )

        response_serializer = SalaryIncrementResponseSerializer(

            result,

            context=self.get_serializer_context()
        )

        return Response(

            response_serializer.data,

            status=status.HTTP_200_OK
        )
        
    
    @action(
        detail=True,
        methods=["post"],
        url_path="deactivate"
    )
    def deactivate(
        self,
        request,
        pk=None, *args, **kwargs
    ):

        employee = self.get_object()

        updated_employee = (
            EmployeeService().deactivate_employee(
                employee.id
            )
        )

        serializer = EmployeeDetailSerializer(

            updated_employee,

            context=self.get_serializer_context()
        )

        return Response(

            serializer.data,

            status=status.HTTP_200_OK
        )
        
    
    @action(
        detail=False,
        methods=["get"],
        url_path="statistics"
    )
    def statistics(self, request, *args, **kwargs):

        service = EmployeeService()
        statistics = service.get_statistics()
        statistics["department_statistics"] = service.get_department_statistics()
        serializer = EmployeeStatisticsSerializer(statistics)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    


class DepartmentViewSet(viewsets.ModelViewSet):

    queryset = Department.objects.all()

    serializer_class = DepartmentSerializer

    permission_classes = [
        IsAuthenticated,
        DepartmentPermission
    ]

    def get_queryset(self):

        return DepartmentService().get_all_departments()

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        department = (
            DepartmentService().create_department(
                **serializer.validated_data
            )
        )

        response_serializer = self.get_serializer(
            department
        )

        return Response(

            response_serializer.data,

            status=status.HTTP_201_CREATED,

            headers=self.get_success_headers(
                response_serializer.data
            )
        )

    def update(self, request, *args, **kwargs):

        partial = kwargs.pop(
            "partial",
            False
        )

        department = self.get_object()

        serializer = self.get_serializer(

            department,

            data=request.data,

            partial=partial
        )

        serializer.is_valid(
            raise_exception=True
        )

        updated_department = (
            DepartmentService().update_department(

                department.id,

                **serializer.validated_data
            )
        )

        return Response(

            self.get_serializer(
                updated_department
            ).data,

            status=status.HTTP_200_OK
        )

    def destroy(self, request, *args, **kwargs):

        department = self.get_object()

        DepartmentService().delete_department(
            department.id
        )

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )
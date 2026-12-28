
from rest_framework.routers import DefaultRouter

from .views import (
    EmployeeViewSet,
    DepartmentViewSet
)

app_name = "employees"

router = DefaultRouter()

router.register(

    r"employees",

    EmployeeViewSet,

    basename="employee"
)

router.register(

    r"departments",

    DepartmentViewSet,

    basename="department"
)

urlpatterns = router.urls
# Employee Management REST API

[![Django API checks and tests](https://github.com/VenkateshKrishnamoorthy89/django-employee-management-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/VenkateshKrishnamoorthy89/django-employee-management-api/actions/workflows/ci.yml)

An enterprise-style portfolio Employee Management REST API developed using Python, Django and Django REST Framework.

This personal portfolio project demonstrates enterprise backend development concepts, including layered architecture, secure authentication, role-based authorization, transactional business operations, API versioning and automated testing.

## Project Objectives

- Demonstrate practical Python and Django REST Framework development skills.
- Apply enterprise software engineering principles to the Django ecosystem.
- Implement secure, maintainable and testable REST APIs.
- Demonstrate transferable backend development experience from Java and Spring Boot.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Django | Backend framework |
| Django REST Framework | REST API development |
| Django ORM | Database operations |
| SQLite | Local development database |
| SimpleJWT | JWT authentication |
| django-filter | API filtering |
| drf-spectacular | OpenAPI and Swagger documentation |
| python-dotenv | Environment configuration |
| Django Test Framework | Automated testing |
| Coverage.py | Code coverage measurement |

## Key Features

### Employee Management

- Employee creation, retrieval, modification and deletion
- Department assignment
- Salary increment operations
- Employee deactivation
- Employee and department statistics
- Business rule validation

### Department Management

- Department CRUD operations
- Employee-department relationships
- Protected department deletion

### Authentication and Authorization

- JWT access and refresh tokens
- Refresh token rotation
- Token blacklisting during logout
- Role-based access control
- Record-level ownership restrictions

### REST API Features

- API versioning
- Centralized business exception handling
- Advanced filtering
- Searching and ordering
- Pagination
- Swagger and OpenAPI documentation

### Engineering Practices

- Layered application architecture
- Repository and service patterns
- Separation of concerns
- Database transactions
- Database constraints and indexes
- Environment-based configuration
- Automated unit and integration testing

## Application Architecture

```mermaid
flowchart TD
    A[REST API Client] --> B[DRF ViewSets]
    B --> C[Service Layer]
    C --> D[Repository Layer]
    D --> E[Django ORM]
    E --> F[(SQLite Database)]
    G[JWT Authentication and RBAC] -.-> B
    H[Serializers and Validation] -.-> B
    I[Global Exception Handler] -.-> B
```

## Role-Based Access Control

| Operation | Admin | Manager | Employee |
|---|---|---|---|
| List employees | All | All | Own record |
| Retrieve employee | All | All | Own record |
| Create employee | Yes | Yes | No |
| Update employee details | Yes | Yes | No |
| Delete employee | Yes | No | No |
| Increase existing salary | Yes | No | No |
| Deactivate employee | Yes | No | No |
| View statistics | Yes | Yes | No |
| View departments | Yes | Yes | Yes |
| Manage departments | Yes | No | No |

## API Endpoints

### Authentication

| Method | Endpoint |
|---|---|
| POST | /api/v1/auth/login/ |
| POST | /api/v1/auth/refresh/ |
| POST | /api/v1/auth/verify/ |
| GET | /api/v1/auth/me/ |
| POST | /api/v1/auth/logout/ |

### Employees

| Method | Endpoint |
|---|---|
| GET | /api/v1/employees/ |
| POST | /api/v1/employees/ |
| GET | /api/v1/employees/{id}/ |
| PUT | /api/v1/employees/{id}/ |
| PATCH | /api/v1/employees/{id}/ |
| DELETE | /api/v1/employees/{id}/ |
| POST | /api/v1/employees/{id}/increase-salary/ |
| POST | /api/v1/employees/{id}/deactivate/ |
| GET | /api/v1/employees/statistics/ |

### Departments

| Method | Endpoint |
|---|---|
| GET | /api/v1/departments/ |
| POST | /api/v1/departments/ |
| GET | /api/v1/departments/{id}/ |
| PUT | /api/v1/departments/{id}/ |
| PATCH | /api/v1/departments/{id}/ |
| DELETE | /api/v1/departments/{id}/ |

## Filtering and Pagination

Example requests:

```http
GET /api/v1/employees/?is_active=true

GET /api/v1/employees/?department_name=IT

GET /api/v1/employees/?min_salary=80000&max_salary=120000

GET /api/v1/employees/?search=Ravi

GET /api/v1/employees/?ordering=-salary

GET /api/v1/employees/?page=1
```

Multiple query parameters can be combined.

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/VenkateshKrishnamoorthy89/django-employee-management-api.git
cd django-employee-management-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to an ignored local `.env` and replace the placeholder secret key with a locally generated Django secret key. Never commit real configuration or database contents.

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Configure application roles

```bash
python manage.py setup_roles
```

### 7. Create a superuser

```bash
python manage.py createsuperuser
```

### 8. Start the application

```bash
python manage.py runserver
```

The application will be available at:

http://127.0.0.1:8000/

## API Documentation

Log in to Django Admin with the superuser account before accessing the restricted API documentation.

- Swagger UI: http://127.0.0.1:8000/api/docs/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- OpenAPI schema: http://127.0.0.1:8000/api/schema/

## Authentication Example

Send a POST request to `/api/v1/auth/login/` with your locally created username and password.

Use the returned access token in subsequent requests:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Automated Testing

The project includes automated tests covering:

- Service-layer business logic
- Serializer validation
- JWT authentication
- Role-based permissions
- REST API endpoints
- API versioning
- Filtering and pagination
- Global exception handling

Run the complete test suite:

```bash
python manage.py test employees.tests -v 2
```

## Code Coverage

```bash
coverage run --source=employees,common --omit="*/tests/*,*/migrations/*" manage.py test employees.tests

coverage report -m

coverage html
```

## Test Results

- Automated tests: 105
- Application statement coverage: 91%

## Future Enhancements

- PostgreSQL integration
- Redis caching
- Docker containerization
- Production deployment
- Background processing using Celery
- Application monitoring and observability

## Related project

See the [Django Learning Lab](https://github.com/VenkateshKrishnamoorthy89/django-learning-lab) for standalone exercises in templates, forms, ORM relationships and REST APIs.

## Project Status

This is a personal learning and technical portfolio project designed to demonstrate practical Django REST Framework skills and enterprise backend development principles.

The application uses SQLite for local development. Production deployment and infrastructure hardening are planned future enhancements.

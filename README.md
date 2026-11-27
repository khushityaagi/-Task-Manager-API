
# Task Manager API

A RESTful Task Management API built using Django REST Framework,
PostgreSQL and Docker, featuring natural-language task creation,
automatic task breakdown, input validation, idempotency, filtering,
searching, ordering and pagination.

## 1. Project Overview

The Task Manager API allows users to create, retrieve, update,
delete and organize tasks through RESTful API endpoints.

It supports natural-language input that converts English
instructions into structured tasks and automatically breaks
larger tasks into smaller subtasks.

The project focuses on backend development, database integrity,
API reliability, error handling and comprehensive testing.

## 2. Key Features

- Complete CRUD operations
- PostgreSQL database integration
- Docker-based database setup
- Natural-language task creation
- Automatic task breakdown
- Parent-child task relationships
- Cascading deletion
- Strict input validation
- Consistent JSON error responses
- Atomic database transactions
- Idempotent POST requests
- Filtering by completion and priority
- Search by title and description
- Ordering by creation date
- Pagination with 10 tasks per page
- Custom priority endpoint
- Automated API testing
- Postman collection with response assertions
- OpenAPI documentation

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| Django REST Framework | REST API development |
| PostgreSQL | Relational database |
| Docker | Database containerization |
| django-filter | API filtering |
| psycopg2-binary | PostgreSQL connectivity |
| Postman | API testing |
| VS Code | Development and debugging |
| Git and GitHub | Version control |

## 4. Project Structure

```text
Task-Manager-API/
â”œâ”€â”€ config/
â”‚   â”œâ”€â”€ settings.py
â”‚   â”œâ”€â”€ urls.py
â”‚   â”œâ”€â”€ asgi.py
â”‚   â””â”€â”€ wsgi.py
â”œâ”€â”€ tasks/
â”‚   â”œâ”€â”€ migrations/
â”‚   â”œâ”€â”€ models.py
â”‚   â”œâ”€â”€ serializers.py
â”‚   â”œâ”€â”€ views.py
â”‚   â”œâ”€â”€ ai.py
â”‚   â”œâ”€â”€ errors.py
â”‚   â”œâ”€â”€ idempotency.py
â”‚   â””â”€â”€ tests.py
â”œâ”€â”€ evidence/
â”‚   â”œâ”€â”€ 01_parser_debug_inspection.png
â”‚   â”œâ”€â”€ 02_breakdown_debug_inspection.png
â”‚   â””â”€â”€ 03_postman_test_results.png
â”œâ”€â”€ .gitignore
â”œâ”€â”€ docker-compose.yml
â”œâ”€â”€ manage.py
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ TESTING_CHECKLIST.md
â”œâ”€â”€ Task_Manager_API.postman_collection.json
â”œâ”€â”€ openapi.yaml
â””â”€â”€ README.md
```

## 5. Installation and Local Setup

### Prerequisites

- Python 3.14 (tested development version)
- Git
- Docker Desktop or Docker Engine with Compose
- Postman (optional, for API testing)

### Step 1: Clone the Repository

```bash
git clone https://github.com/khushityaagi/-Task-Manager-API.git
cd ./-Task-Manager-API
```

### Step 2: Create a Virtual Environment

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

### Step 3: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Start PostgreSQL Using Docker

Ensure Docker is running, then execute:

```bash
docker compose up -d
```

Verify the container:

```bash
docker compose ps
```

Local database configuration:

| Parameter | Value |
|---|---|
| Database engine | PostgreSQL |
| Database name | task_manager |
| Database user | task_user |
| Host | 127.0.0.1 |
| Port | 5432 |
| Container | task_manager_db |

The Docker Compose configuration supplies local development
database settings. These settings are not intended for
production use.

### Step 5: Apply Database Migrations

```bash
python manage.py migrate
```

### Step 6: Start Django Server

```bash
python manage.py runserver
```

Base API URL:

```text
http://127.0.0.1:8000/api/tasks/
```

No external AI API key is required because the natural-language
implementation is rule-based.

## 6. Task Data Model

| Field | Type | Description |
|---|---|---|
| id | Integer | Automatically generated ID |
| title | String | Required task title |
| description | Text | Required task description |
| completed | Boolean | Defaults to false |
| due_date | Date | Optional YYYY-MM-DD date |
| recurrence | String | Optional monthly recurrence |
| priority | String | low, medium or high |
| parent | Foreign Key | Optional parent task |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last modification timestamp |

The default priority is medium.

The parent field establishes a self-referencing relationship.
Deleting a parent task also deletes its associated subtasks.

Nested subtasks are not permitted.

## 7. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/tasks/ | List tasks |
| POST | /api/tasks/ | Create task |
| GET | /api/tasks/{id}/ | Retrieve task |
| PUT | /api/tasks/{id}/ | Update task |
| PATCH | /api/tasks/{id}/ | Partially update task |
| DELETE | /api/tasks/{id}/ | Delete task |
| POST | /api/tasks/from-text/ | Create task from text |
| GET | /api/tasks/{id}/subtasks/ | List subtasks |
| POST | /api/tasks/{id}/subtasks/ | Create subtask |
| POST | /api/tasks/{id}/breakdown/ | Generate subtasks |
| GET | /api/tasks/priority/{level}/ | List tasks by priority |

## 8. API Request and Response Examples

The IDs, dates and timestamps below are illustrative.
Actual responses depend on database contents and execution time.

### 8.1 Create a Task

POST /api/tasks/

Request:

```json
{
  "title": "Prepare for interview",
  "description": "Practice DSA and revise Python",
  "completed": false,
  "priority": "high",
  "due_date": "2026-12-01"
}
```

Response: HTTP 201 Created

```json
{
  "id": 1,
  "title": "Prepare for interview",
  "description": "Practice DSA and revise Python",
  "completed": false,
  "due_date": "2026-12-01",
  "recurrence": null,
  "priority": "high",
  "parent": null,
  "created_at": "2026-11-28T10:00:00Z",
  "updated_at": "2026-11-28T10:00:00Z"
}
```

### 8.2 List All Tasks

GET /api/tasks/

Response: HTTP 200 OK

Example of an empty paginated result:

```json
{
  "count": 0,
  "next": null,
  "previous": null,
  "results": []
}
```

When tasks exist, results contains up to 10 complete
task objects per page.

### 8.3 Retrieve a Task

GET /api/tasks/1/

Response: HTTP 200 OK

Returns the complete task object described in Section 8.1.

If the task does not exist, the API returns HTTP 404.

### 8.4 Update a Task

PUT /api/tasks/1/

Request:

```json
{
  "title": "Interview preparation",
  "description": "Practice Python and problem solving",
  "completed": false,
  "priority": "high",
  "due_date": "2026-12-01"
}
```

Response: HTTP 200 OK

Returns the complete updated task object.

### 8.5 Partially Update a Task

PATCH /api/tasks/1/

Request:

```json
{
  "completed": true
}
```

Response: HTTP 200 OK

Returns the complete task object with completed set to true.

### 8.6 Delete a Task

DELETE /api/tasks/1/

Response: HTTP 204 No Content

No response body is returned.

Associated subtasks are deleted through the cascading
parent-child relationship.

### 8.7 Create a Task from Natural Language

POST /api/tasks/from-text/

Request:

```json
{
  "text": "Remind me to pay rent tomorrow"
}
```

Response: HTTP 201 Created

```json
{
  "id": 2,
  "title": "Pay rent",
  "description": "Remind me to pay rent tomorrow",
  "completed": false,
  "due_date": "2026-11-29",
  "recurrence": null,
  "priority": "medium",
  "parent": null,
  "created_at": "2026-11-28T10:05:00Z",
  "updated_at": "2026-11-28T10:05:00Z"
}
```

The due date is calculated relative to the server's current
local date.

Monthly recurrence example:

```json
{
  "text": "Remind me to pay rent on the 1st of every month"
}
```

The parser calculates the next applicable due date and
sets recurrence to monthly.

### 8.8 Create a Subtask

POST /api/tasks/1/subtasks/

Request:

```json
{
  "title": "Practice arrays",
  "description": "Solve array problems",
  "priority": "high"
}
```

Response: HTTP 201 Created

```json
{
  "id": 3,
  "title": "Practice arrays",
  "description": "Solve array problems",
  "completed": false,
  "due_date": null,
  "recurrence": null,
  "priority": "high",
  "parent": 1,
  "created_at": "2026-11-28T10:10:00Z",
  "updated_at": "2026-11-28T10:10:00Z"
}
```

### 8.9 Retrieve Subtasks

GET /api/tasks/1/subtasks/

Response: HTTP 200 OK

Returns an array of complete task objects associated with
the specified parent.

If no subtasks exist, the response is:

```json
[]
```

### 8.10 Automatic Task Breakdown

POST /api/tasks/1/breakdown/

Request:

```json
{}
```

For a parent task with the description:

Practice DSA and revise Python

The breakdown function generates:

- Practice DSA
- Revise Python

Response: HTTP 201 Created

Returns an array of complete newly created subtask objects.

Every generated subtask is validated before any database
record is created.

If one generated subtask is invalid, the entire request
is rejected without partial database changes.

### 8.11 Retrieve Tasks by Priority

GET /api/tasks/priority/high/

Response: HTTP 200 OK

Returns a paginated list of high-priority tasks.

Valid priority levels:

- low
- medium
- high

Invalid priority levels return HTTP 400.

## 9. Filtering, Searching and Ordering

| Feature | Example |
|---|---|
| Pagination | /api/tasks/?page=2 |
| Completed tasks | /api/tasks/?completed=true |
| Incomplete tasks | /api/tasks/?completed=false |
| Priority filter | /api/tasks/?priority=high |
| Search | /api/tasks/?search=rent |
| Newest first | /api/tasks/?ordering=-created_at |
| Oldest first | /api/tasks/?ordering=created_at |

Search is supported across title and description.

Pagination returns a maximum of 10 tasks per page.

Query parameters can be combined:

```text
/api/tasks/?completed=true&priority=high&search=rent&ordering=-created_at&page=2
```

The combined functionality was verified through manual
API testing and the Postman collection.

## 10. Input Validation and Error Handling

The API validates incoming request data and generated
natural-language output before saving records.

Validation rules:

- Title must be a non-empty string.
- Description must be a non-empty string.
- Completed must be a boolean.
- Due date must be a valid YYYY-MM-DD date or null.
- Priority must be low, medium or high.
- Natural-language text must be a non-empty string.
- Nested subtasks are prohibited.
- A task cannot be its own parent.

Example invalid request:

```json
{
  "title": "",
  "description": "Example task"
}
```

Response: HTTP 400 Bad Request

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "details": [
      {
        "field": "title",
        "issue": "must not be empty"
      }
    ]
  }
}
```

Task not found example:

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Task not found",
    "details": []
  }
}
```

### HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful deletion |
| 400 | Invalid request or validation failure |
| 404 | Resource not found |
| 422 | Idempotency conflict |
| 502 | Parser or breakdown failure |

## 11. Natural-Language Implementation

The natural-language functionality is implemented in
tasks/ai.py using deterministic rule-based processing.

### Parser Function

```python
parse_task_text(text, today)
```

Responsibilities:

- Accept natural-language input.
- Extract and normalize the task title.
- Preserve the original description.
- Calculate tomorrow's date.
- Recognize monthly recurrence.
- Calculate the next applicable monthly due date.
- Return structured task data.

The generated dictionary is validated using TaskSerializer
before database insertion.

### Breakdown Function

```python
break_down_task(task)
```

Responsibilities:

- Read the parent task description.
- Split descriptions using commas and the word and.
- Generate individual subtasks.
- Inherit the parent task priority.
- Return a list of subtask dictionaries.

Generated subtasks are validated before saving.

Django transaction.atomic() ensures all validated subtasks
are saved together.

## 12. Idempotency

The API supports an optional Idempotency-Key header on:

- POST /api/tasks/
- POST /api/tasks/from-text/
- POST /api/tasks/{id}/breakdown/

Example header:

```text
Idempotency-Key: task-create-001
```

Behavior:

| Scenario | Result |
|---|---|
| New key | Process request normally |
| Same key and same request | Replay original successful response |
| Same key and different body or endpoint | HTTP 422 |
| Failed request | Key is not consumed |
| Request without key | Process normally |

The original successful response is stored in memory.

Example conflict response:

```json
{
  "error": {
    "code": "IDEMPOTENCY_CONFLICT",
    "message": "Idempotency key already used for a different request",
    "details": []
  }
}
```

Duplicate prevention was verified directly in PostgreSQL.

Automated testing also confirms that the natural-language
parser is called only once during an idempotent retry.

## 13. Database Integrity

The application protects data integrity through:

- Serializer validation
- Foreign-key relationships
- Cascading deletion
- Nested subtask prevention
- Atomic transactions
- Idempotent request handling
- Validation of generated natural-language output

Database inspection confirmed that duplicate requests
did not create additional records.

## 14. Testing and Verification

The project was tested using:

- Django REST Framework Browsable API
- PowerShell HTTP requests
- PostgreSQL database queries
- Django automated tests
- VS Code Python debugger
- Postman Collection Runner

### Automated Tests

Run:

```bash
python manage.py test tasks -v 2
```

Actual results:

| Metric | Result |
|---|---|
| Automated tests | 7 |
| Passed | 7 |
| Failed | 0 |

The tests cover invalid parser output, incorrect output
types, parser idempotency, atomic breakdown validation,
impossible dates, unknown tasks and nested subtasks.

### Postman Results

| Metric | Result |
|---|---|
| API requests | 61 |
| Test assertions | 131 |
| Passed assertions | 131 |
| Failed assertions | 0 |
| Execution errors | 0 |
| Success rate | 100% |
| Average response time | 29 ms |

These results were recorded during local development
on November 28, 2026.

To reproduce the Postman tests:

1. Start Docker and Django.
2. Open Postman.
3. Import Task_Manager_API.postman_collection.json.
4. Open the Collection Runner.
5. Select all requests.
6. Run the collection locally.
7. Review the response assertions.

The collection creates and modifies test records.
Run it against a development database.

[Download Postman collection](Task_Manager_API.postman_collection.json)

### Invalid Parser Output Simulation

The parser was temporarily modified to return an empty title.

Observed results:

- HTTP response: 502 Bad Gateway
- Database records before request: 19
- Database records after request: 19
- Invalid records created: 0

The original parser was restored after testing.

## 15. Testing Evidence

### Natural-Language Parser Inspection

![Parser debugger evidence](evidence/01_parser_debug_inspection.png)

### Automatic Breakdown Inspection

![Breakdown debugger evidence](evidence/02_breakdown_debug_inspection.png)

### Postman Collection Results

![Postman test results](evidence/03_postman_test_results.png)

## 16. Review of AI-Assisted Testing

AI assistance was used to generate and improve the
testing checklist.

Additional edge cases identified during review included:

- Invalid parser output types.
- Parser-generated empty titles.
- Duplicate parser execution.
- Partial saving of invalid breakdown output.
- Nested subtasks.
- Reusing idempotency keys after failed requests.
- Combined query parameters.
- Database-level duplicate prevention.
- Cascading deletion verification.

These cases were incorporated into manual testing,
automated tests and the Postman testing workflow.

For detailed results:

[View Testing Checklist](TESTING_CHECKLIST.md)

## 17. OpenAPI Documentation

The OpenAPI specification documents available endpoints,
request schemas, response schemas, query parameters,
idempotency headers and error responses.

[View OpenAPI Specification](openapi.yaml)

The YAML specification can be imported into Swagger Editor
for interactive documentation.

## 18. Security and Configuration

- Virtual environment files are excluded from Git.
- Environment files are excluded from Git.
- No external AI API key is required.
- Development configuration is intended for local use.
- Production deployments require secure secrets,
  authentication and appropriate Django settings.

## 19. Known Limitations

- Natural-language processing is rule-based rather than
  powered by an external large language model.
- Only supported date and recurrence patterns are parsed.
- Monthly recurrence is stored as metadata; automatic
  recurring task scheduling is not implemented.
- Idempotency storage is in memory and resets when
  the Django process restarts.
- Idempotency storage is not shared across multiple
  application processes.
- Production authentication and authorization are not
  implemented.
- The development server is not intended for production.

## 20. Future Improvements

- Persistent idempotency using Redis or PostgreSQL.
- User authentication and authorization.
- User-specific task management.
- Advanced natural-language date extraction.
- Optional LLM integration.
- Automated recurring task scheduling.
- Production deployment.
- CI/CD integration.
- API rate limiting.

## 21. Author

Developed by Khushi Tyagi.

GitHub:
https://github.com/khushityaagi

Project repository:
https://github.com/khushityaagi/-Task-Manager-API



# Task Manager API

A RESTful backend application built with Django REST Framework and PostgreSQL for managing tasks and subtasks through structured API requests and natural-language instructions.

The project goes beyond basic CRUD operations by handling duplicate requests, validating generated data, maintaining database consistency and supporting flexible task retrieval.

**Python | Django REST Framework | PostgreSQL | Docker | Postman**

## Project Highlights

| Metric | Result |
|---|---|
| REST API operations | 11 |
| Postman requests executed | 61 |
| Postman assertions passed | 131/131 |
| Automated tests passed | 7/7 |
| OpenAPI validation | Passed |

## Key Features

- Complete CRUD operations for tasks.
- Natural-language task creation with due date extraction.
- Monthly recurrence recognition.
- Automatic breakdown of tasks into subtasks.
- Parent-child relationships with cascading deletion.
- Idempotent POST requests to prevent duplicate creation.
- Input validation and structured error responses.
- Atomic transactions for automatic task breakdown.
- Filtering, searching, ordering and pagination.

## Technology Stack

| Technology | Usage |
|---|---|
| Python | Backend logic |
| Django | Application framework and ORM |
| Django REST Framework | REST API development |
| PostgreSQL | Database |
| Docker Compose | Database containerization |
| django-filter | API filtering |
| Postman | API testing |
| OpenAPI 3.0.3 | API documentation |

## Project Structure

```text
Task-Manager-API/
|-- config/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   |-- wsgi.py
|
|-- tasks/
|   |-- migrations/
|   |-- models.py
|   |-- serializers.py
|   |-- views.py
|   |-- ai.py
|   |-- errors.py
|   |-- idempotency.py
|   |-- tests.py
|
|-- evidence/
|   |-- 01_parser_debug_inspection.png
|   |-- 02_breakdown_debug_inspection.png
|   |-- 03_postman_test_results.png
|
|-- docker-compose.yml
|-- requirements.txt
|-- manage.py
|-- openapi.yaml
|-- TESTING_CHECKLIST.md
|-- Task_Manager_API.postman_collection.json
|-- .gitignore
|-- README.md
```

## Getting Started

### Prerequisites

- Python 3.14 (tested development version)
- Git
- Docker Desktop or Docker Engine with Compose
- Postman (optional)

### 1. Clone the repository

```bash
git clone https://github.com/khushityaagi/-Task-Manager-API.git Task-Manager-API
cd Task-Manager-API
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
python -m pip install -r requirements.txt
```

### 4. Start PostgreSQL

Ensure Docker is running.

```bash
docker compose up -d
```

Verify that the database container is running:

```bash
docker compose ps
```

The local database configuration is defined in `docker-compose.yml` and `config/settings.py`.

| Parameter | Value |
|---|---|
| Database | task_manager |
| User | task_user |
| Host | 127.0.0.1 |
| Port | 5432 |
| Container | task_manager_db |

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Run the application

```bash
python manage.py runserver
```

Open the API in your browser:

http://127.0.0.1:8000/api/tasks/

No external AI service or API key is required.

## Database Design

The application uses a single Task model with a self-referencing foreign key to represent parent tasks and their subtasks.

| Field | Type | Description |
|---|---|---|
| id | Integer | Auto-generated identifier |
| title | String | Required, maximum 255 characters |
| description | Text | Required task description |
| completed | Boolean | Default: false |
| due_date | Date | Optional due date |
| recurrence | String | Optional monthly recurrence |
| priority | String | low, medium or high |
| parent | Foreign Key | Optional parent task |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last modification timestamp |

Priority defaults to `medium`. Deleting a parent task also deletes its associated subtasks. Nested subtasks are not permitted.

## API Reference

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Description | Success Status |
|---|---|---|---|
| GET | `/api/tasks/` | List tasks | 200 |
| POST | `/api/tasks/` | Create a task | 201 |
| GET | `/api/tasks/{id}/` | Retrieve a task | 200 |
| PUT | `/api/tasks/{id}/` | Update a task | 200 |
| PATCH | `/api/tasks/{id}/` | Partially update a task | 200 |
| DELETE | `/api/tasks/{id}/` | Delete a task | 204 |
| POST | `/api/tasks/from-text/` | Create a task from text | 201 |
| GET | `/api/tasks/{id}/subtasks/` | Retrieve subtasks | 200 |
| POST | `/api/tasks/{id}/subtasks/` | Create a subtask | 201 |
| POST | `/api/tasks/{id}/breakdown/` | Generate subtasks | 201 |
| GET | `/api/tasks/priority/{level}/` | Retrieve tasks by priority | 200 |

Complete request and response schemas are available in the [OpenAPI specification](openapi.yaml).

## API Examples

The following examples use illustrative IDs, dates and timestamps. Each example assumes the referenced task exists.

### Create a Task

`POST /api/tasks/`

Request:

```json
{
  "title": "Prepare for interview",
  "description": "Practice DSA and revise Python",
  "priority": "high",
  "due_date": "2026-12-01"
}
```

Response: `201 Created`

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

### Retrieve, Update and Delete Tasks

| Request | Example body | Response |
|---|---|---|
| `GET /api/tasks/1/` | None | Complete task object |
| `PUT /api/tasks/1/` | `{"title":"Interview preparation","description":"Practice Python"}` | Updated task object |
| `PATCH /api/tasks/1/` | `{"completed":true}` | Updated task object |
| `DELETE /api/tasks/1/` | None | 204, no response body |

Retrieving, updating or deleting a nonexistent task returns `404 Not Found`.

### Natural-Language Task Creation

`POST /api/tasks/from-text/`

Request:

```json
{
  "text": "Remind me to pay rent tomorrow"
}
```

Response: `201 Created`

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

In this example, the reference date is November 28, 2026. The actual due date is calculated using the server's current local date.

Monthly recurrence example:

```json
{
  "text": "Remind me to pay rent on the 1st of every month"
}
```

The parser calculates the next applicable due date and stores `monthly` in the recurrence field.

### Create a Subtask

`POST /api/tasks/1/subtasks/`

Request:

```json
{
  "title": "Practice arrays",
  "description": "Solve array problems",
  "priority": "high"
}
```

Response: `201 Created`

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

To retrieve the subtasks of a parent:

`GET /api/tasks/1/subtasks/`

Response: `200 OK`

Returns an array of complete subtask objects. If no subtasks exist, the response is `[]`.

### Automatic Task Breakdown

`POST /api/tasks/1/breakdown/`

Request:

```json
{}
```

For a parent task with the description `Practice DSA and revise Python`, the endpoint generates two subtasks.

Response: `201 Created`

```json
[
  {
    "id": 4,
    "title": "Practice DSA",
    "description": "Practice DSA",
    "completed": false,
    "due_date": null,
    "recurrence": null,
    "priority": "high",
    "parent": 1,
    "created_at": "2026-11-28T10:15:00Z",
    "updated_at": "2026-11-28T10:15:00Z"
  },
  {
    "id": 5,
    "title": "Revise Python",
    "description": "revise Python",
    "completed": false,
    "due_date": null,
    "recurrence": null,
    "priority": "high",
    "parent": 1,
    "created_at": "2026-11-28T10:15:01Z",
    "updated_at": "2026-11-28T10:15:01Z"
  }
]
```

Generated subtasks inherit the parent's priority. Every subtask is validated before any records are saved.

## Filtering, Search and Pagination

| Feature | Query |
|---|---|
| Completed tasks | `?completed=true` |
| Incomplete tasks | `?completed=false` |
| Priority | `?priority=high` |
| Search | `?search=rent` |
| Newest first | `?ordering=-created_at` |
| Oldest first | `?ordering=created_at` |
| Pagination | `?page=2` |

These parameters can be combined in a single request:

```text
/api/tasks/?completed=true&priority=high&search=rent&ordering=-created_at&page=2
```

The task list and custom priority endpoint return a maximum of 10 records per page.

Example empty paginated response:

```json
{
  "count": 0,
  "next": null,
  "previous": null,
  "results": []
}
```

For priority-specific retrieval:

```text
GET /api/tasks/priority/high/
```

This returns a paginated list containing high-priority tasks. Supported levels are `low`, `medium` and `high`. An unsupported level returns HTTP 400.

## Implementation Details

### Natural-Language Processing

The natural-language functionality is implemented in `tasks/ai.py` using regular expressions and Python date utilities.

Two functions handle the processing:

- `parse_task_text(text, today)` extracts a title, preserves the original description and interprets supported date and recurrence expressions.
- `break_down_task(task)` splits a task description using commas and the word "and" to generate smaller tasks.

The implementation is deterministic and does not depend on an external language model.

### Database Integrity

Both user-provided and generated task data pass through serializer validation before database insertion.

For automatic breakdown, all generated subtasks are validated first and then saved inside a `transaction.atomic()` block. If any generated item is invalid, no subtasks are created.

The self-referencing foreign key also ensures associated subtasks are removed when their parent is deleted.

### Idempotency

Repeated requests can create duplicate database records, particularly when a client retries after a network failure.

To prevent this, the following endpoints accept an optional `Idempotency-Key` header:

- `POST /api/tasks/`
- `POST /api/tasks/from-text/`
- `POST /api/tasks/{id}/breakdown/`

Example header:

```text
Idempotency-Key: task-create-001
```

| Scenario | Behavior |
|---|---|
| New key | Process normally |
| Same key, body and endpoint | Replay the original successful response |
| Same key with a different body or endpoint | Return HTTP 422 |
| Failed request | Allow the key to be reused |
| No key | Process normally |

Successful responses are stored in memory.

PostgreSQL verification confirmed that repeated requests with the same key did not create duplicate records. An automated test also verified that the parser was called only once during an idempotent retry.

## Validation and Error Handling

Validation rules include:

- Non-empty string values for title and description.
- Boolean values for completion status.
- Valid calendar dates in `YYYY-MM-DD` format or null.
- Supported priority values.
- Valid parent-child relationships.
- Non-empty natural-language input.

Invalid request example:

```json
{
  "title": "",
  "description": "Example task"
}
```

Response: `400 Bad Request`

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

Example idempotency conflict: `422`

```json
{
  "error": {
    "code": "IDEMPOTENCY_CONFLICT",
    "message": "Idempotency key already used for a different request",
    "details": []
  }
}
```

Example invalid parser output: `502`

```json
{
  "error": {
    "code": "PARSER_INVALID_OUTPUT",
    "message": "Parser returned invalid data",
    "details": [
      {
        "field": "title",
        "issue": "must not be empty"
      }
    ]
  }
}
```

### HTTP Status Codes

| Status | Description |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Resource deleted |
| 400 | Invalid input or operation |
| 404 | Resource not found |
| 422 | Idempotency conflict |
| 502 | Parser or breakdown failure |

## Testing and Verification

Testing was performed using Django automated tests, Postman, PowerShell, PostgreSQL queries and the VS Code debugger.

### Automated Tests

Run the test suite:

```bash
python manage.py test tasks -v 2
```

| Test Case | Result |
|---|---|
| Impossible date validation | Passed |
| Invalid parser output | Passed |
| Incorrect parser output type | Passed |
| Invalid breakdown output | Passed |
| Nested subtask prevention | Passed |
| Parser idempotency | Passed |
| Unknown task ID | Passed |

**Result: 7 out of 7 automated tests passed.**

### Postman Collection

The Postman collection was executed against the local Django server connected to PostgreSQL on November 28, 2026.

| Metric | Result |
|---|---|
| Requests executed | 61 |
| Assertions passed | 131 |
| Assertions failed | 0 |
| Assertions skipped | 0 |
| Execution errors | 0 |

![Postman collection execution results](evidence/03_postman_test_results.png)

To reproduce the tests:

1. Start PostgreSQL and the Django server.
2. Import the [Postman collection](Task_Manager_API.postman_collection.json).
3. Open Collection Runner.
4. Select all requests and run one local iteration.
5. Review the assertion results.

The collection creates and modifies test records. Use a development database.

### Invalid Parser Output Test

The parser was temporarily modified to return an empty task title. This was done to verify that generated data cannot bypass validation.

| Verification | Result |
|---|---|
| Database records before request | 19 |
| HTTP response | 502 |
| Database records after request | 19 |
| Invalid records created | 0 |

The original parser implementation was restored after testing.

### Debugging Evidence

#### Natural-Language Parser

A breakpoint was placed before the parser returned its result. The debugger was used to inspect the generated title, description and calculated due date.

![Natural-language parser debugging](evidence/01_parser_debug_inspection.png)

#### Automatic Task Breakdown

A breakpoint was placed before the breakdown function returned its generated subtasks. The inspection confirmed that two subtasks were generated with the expected titles, completion status and inherited priority.

![Automatic task breakdown debugging](evidence/02_breakdown_debug_inspection.png)

### Review of AI-Assisted Testing

The initial AI-assisted testing checklist focused primarily on standard API operations and successful responses.

During review, additional edge cases were included:

- Invalid parser output and incorrect return types.
- Repeated requests and duplicate parser execution.
- Reusing idempotency keys after failed requests.
- Invalid breakdown output and partial database changes.
- Nested subtask prevention.
- Database-level verification of cascading deletion and duplicate prevention.
- Combined filtering, search, ordering and pagination.

These cases were tested through automated tests, manual API requests and database inspection.

[View the detailed testing checklist](TESTING_CHECKLIST.md)

## API Documentation

The repository includes an OpenAPI 3.0.3 specification covering all 11 API operations, request and response schemas, query parameters, idempotency headers and error responses.

[View OpenAPI specification](openapi.yaml)

The specification can be imported into Swagger Editor.

To validate it locally:

```bash
python -m pip install openapi-spec-validator
openapi-spec-validator openapi.yaml
```

Recorded validation result:

```text
openapi.yaml: OK
```

## Design Considerations

The current implementation is intended for local development and backend evaluation.

- Natural-language processing supports predefined patterns rather than unrestricted language understanding.
- Monthly recurrence is stored as metadata; automatic recurring task scheduling is not implemented.
- Idempotency storage is process-local and resets when the server restarts.
- Authentication, authorization and production deployment are outside the current scope.

For a production application, persistent idempotency storage, authentication and secure deployment configuration would be the next priorities.

## Author

**Khushi Tyagi**

[GitHub](https://github.com/khushityaagi)

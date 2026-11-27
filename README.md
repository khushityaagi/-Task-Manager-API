
# Task Manager API

A RESTful backend application for creating, organizing and managing tasks, built with Django REST Framework, PostgreSQL and Docker.

The idea behind this project is to simplify task management by allowing users to create tasks through structured API requests or everyday English instructions. Beyond basic CRUD operations, the application focuses on reliable request handling, database consistency, natural-language processing and automated testing.

## Project Highlights

| Metric | Result |
|---|---|
| REST API operations | 11 |
| Postman requests executed | 61 |
| Postman assertions passed | 131/131 |
| Automated tests passed | 7/7 |
| Test success rate | 100% |
| OpenAPI validation | Passed |

## Features

- Create, retrieve, update and delete tasks.
- Convert natural-language instructions into structured tasks.
- Calculate due dates and recognize monthly recurrence.
- Automatically break larger tasks into smaller subtasks.
- Maintain parent-child task relationships with cascading deletion.
- Prevent duplicate creation through idempotent requests.
- Validate user input and generated task data before saving.
- Ensure atomic database transactions during task breakdown.
- Filter tasks by completion status and priority.
- Search across task titles and descriptions.
- Order tasks by creation date.
- Paginate results with 10 tasks per page.
- Return consistent and structured error responses.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Django | Application framework |
| Django REST Framework | REST API implementation |
| PostgreSQL | Relational database |
| Docker Compose | Database containerization |
| django-filter | Query filtering |
| psycopg2-binary | PostgreSQL connectivity |
| Postman | API testing |
| OpenAPI | API documentation |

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
- Postman (optional, for API testing)

### 1. Clone the repository

```bash
git clone https://github.com/khushityaagi/-Task-Manager-API.git Task-Manager-API
cd Task-Manager-API
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate on Windows:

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

Make sure Docker is running.

```bash
docker compose up -d
```

Verify the database container:

```bash
docker compose ps
```

The application uses PostgreSQL with the following local configuration:

| Parameter | Value |
|---|---|
| Database | task_manager |
| Username | task_user |
| Host | 127.0.0.1 |
| Port | 5432 |
| Container | task_manager_db |

Database configuration is available in `docker-compose.yml` and `config/settings.py`.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Start the application

```bash
python manage.py runserver
```

The API is available at:

http://127.0.0.1:8000/api/tasks/

The Django REST Framework browsable interface can be used to interact with the endpoints directly.

No external AI API key is required.

## Task Data Model

| Field | Type | Description |
|---|---|---|
| id | Integer | Automatically generated identifier |
| title | String | Required task title |
| description | Text | Required task description |
| completed | Boolean | Defaults to false |
| due_date | Date | Optional due date |
| recurrence | String | Optional monthly recurrence |
| priority | String | low, medium or high |
| parent | Foreign Key | Optional parent task |
| created_at | DateTime | Creation timestamp |
| updated_at | DateTime | Last modification timestamp |

Tasks use a self-referencing foreign key to establish parent-child relationships. Deleting a parent task also removes its associated subtasks.

## API Reference

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Description | Status |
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

Detailed request and response schemas are available in the [OpenAPI specification](openapi.yaml).

## API Examples

The following IDs, dates and timestamps are illustrative. Actual values depend on the database and execution time.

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

Title and description are required. Priority defaults to `medium`, and completion defaults to `false`.

### Retrieve, Update and Delete

| Request | Example request body | Response |
|---|---|---|
| `GET /api/tasks/1/` | None | 200, complete task object |
| `PUT /api/tasks/1/` | `{"title":"Interview preparation","description":"Revise Python","priority":"high"}` | 200, updated task |
| `PATCH /api/tasks/1/` | `{"completed":true}` | 200, updated task |
| `DELETE /api/tasks/1/` | None | 204, no response body |

Requests for nonexistent tasks return `404 Not Found`.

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

The parser extracts the task title and calculates the due date relative to the server's current local date.

Monthly recurrence is also supported.

```json
{
  "text": "Remind me to pay rent on the 1st of every month"
}
```

The next applicable due date is calculated, and recurrence is stored as `monthly`.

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

To retrieve the parent's subtasks:

`GET /api/tasks/1/subtasks/`

The API returns `200 OK` with an array of complete subtask objects, or an empty array when no subtasks exist.

Nested subtasks are not allowed.

### Automatic Task Breakdown

`POST /api/tasks/1/breakdown/`

Request:

```json
{}
```

For a parent task with the description:

```text
Practice DSA and revise Python
```

The API generates two subtasks:

- Practice DSA
- Revise Python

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
    "created_at": "2026-11-28T10:15:00Z",
    "updated_at": "2026-11-28T10:15:00Z"
  }
]
```

Each generated subtask inherits the parent's priority. All generated records are validated before saving, preventing partially created subtasks when the breakdown contains invalid data.

## Filtering, Search and Pagination

| Feature | Example |
|---|---|
| Completed tasks | `/api/tasks/?completed=true` |
| Incomplete tasks | `/api/tasks/?completed=false` |
| Priority filter | `/api/tasks/?priority=high` |
| Search | `/api/tasks/?search=rent` |
| Newest first | `/api/tasks/?ordering=-created_at` |
| Oldest first | `/api/tasks/?ordering=created_at` |
| Pagination | `/api/tasks/?page=2` |

Query parameters can be combined:

```text
/api/tasks/?completed=true&priority=high&search=rent&ordering=-created_at&page=2
```

Both the task list and the custom priority endpoint return paginated results.

Example empty response:

```json
{
  "count": 0,
  "next": null,
  "previous": null,
  "results": []
}
```

Each page contains up to 10 task objects.

The custom priority endpoint is available at:

```text
GET /api/tasks/priority/high/
```

Valid priority levels are `low`, `medium` and `high`. Invalid levels return `400 Bad Request`.

## Implementation Details

### Natural-Language Processing

The natural-language functionality is implemented in `tasks/ai.py` using a rule-based approach.

```python
parse_task_text(text, today)
```

This function extracts the task title, preserves the description, identifies supported date expressions and returns structured task data.

```python
break_down_task(task)
```

This function splits a parent task's description using commas and the word "and", generating individual subtask dictionaries.

Both functions return data that passes through `TaskSerializer` before database insertion.

The breakdown endpoint uses `transaction.atomic()` to ensure that all validated subtasks are saved together.

### Idempotency

Network failures or repeated client requests can cause duplicate records. To address this, the API supports an optional `Idempotency-Key` header on:

- `POST /api/tasks/`
- `POST /api/tasks/from-text/`
- `POST /api/tasks/{id}/breakdown/`

Example header:

```text
Idempotency-Key: task-create-001
```

| Scenario | Behavior |
|---|---|
| New key | Process the request normally |
| Same key and same request | Return the original successful response |
| Same key and different body or endpoint | Return HTTP 422 |
| Failed request | Allow the key to be reused |
| No key provided | Process normally |

Database verification confirmed that retrying requests with the same key did not create duplicate records.

Automated testing also confirmed that the natural-language parser executes only once during an idempotent retry.

## Validation and Error Handling

The API validates both incoming requests and generated task data.

Validation includes:

- Non-empty titles and descriptions.
- Strict boolean values for completion status.
- Valid calendar dates in YYYY-MM-DD format.
- Supported priority values.
- Valid parent-child relationships.
- Prevention of nested subtasks.
- Non-empty natural-language input.

Example invalid request:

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

Example idempotency conflict:

```json
{
  "error": {
    "code": "IDEMPOTENCY_CONFLICT",
    "message": "Idempotency key already used for a different request",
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
| 400 | Invalid input or operation |
| 404 | Resource not found |
| 422 | Idempotency conflict |
| 502 | Parser or breakdown failure |

## Testing and Results

The application was tested locally using Django automated tests, Postman, PowerShell, PostgreSQL queries and the VS Code debugger.

### Automated Tests

Run the test suite using:

```bash
python manage.py test tasks -v 2
```

| Test Case | Result |
|---|---|
| Impossible date validation | Passed |
| Invalid breakdown output | Passed |
| Invalid parser output | Passed |
| Nested subtask prevention | Passed |
| Parser idempotency | Passed |
| Unknown task ID | Passed |
| Incorrect parser output type | Passed |

All 7 automated tests passed successfully.

### Postman Testing

A collection containing 61 API requests was executed against the local Django server on November 28, 2026.

| Metric | Result |
|---|---|
| Requests executed | 61 |
| Total assertions | 131 |
| Passed assertions | 131 |
| Failed assertions | 0 |
| Skipped assertions | 0 |
| Execution errors | 0 |
| Success rate | 100% |
| Average response time | 29 ms |
| Execution duration | 6.843 seconds |

![Postman test results](evidence/03_postman_test_results.png)

To reproduce the results, import the [Postman collection](Task_Manager_API.postman_collection.json), start the application and run all requests in order for one iteration.

The collection creates and modifies test records, so it should be executed against a development database.

### Invalid Parser Output Simulation

One important test involved temporarily modifying the parser to return an empty task title.

The API correctly rejected the generated data:

| Verification | Result |
|---|---|
| Database records before request | 19 |
| HTTP response | 502 |
| Database records after request | 19 |
| Invalid records created | 0 |

The original parser implementation was restored after testing.

This confirmed that invalid generated data does not reach the database.


### Debugger Inspection

Breakpoints were used to inspect generated task data before database insertion.

#### Natural-Language Parser

The debugger confirms correct title extraction and due date calculation.

![Parser Debug Inspection](evidence/01_parser_debug_inspection.png)

#### Automatic Task Breakdown

The debugger confirms that two valid subtasks were generated with the inherited parent priority.

![Breakdown Debug Inspection](evidence/02_breakdown_debug_inspection.png)


### Review of AI-Assisted Testing

AI assistance was used to prepare the initial testing checklist. During review, additional edge cases were identified beyond standard successful API requests.

These included incorrect parser output types, duplicate parser execution, failed idempotency requests, nested subtasks, partially invalid breakdown output and database-level duplicate prevention.

The additional cases were incorporated into manual and automated testing to verify behavior under failure conditions.

[View the complete testing checklist](TESTING_CHECKLIST.md)

## API Documentation

The hand-written OpenAPI 3.0.3 specification includes all 11 API operations, request schemas, response schemas, query parameters, idempotency headers and error responses.

[View OpenAPI specification](openapi.yaml)

The specification was validated successfully using:

```bash
openapi-spec-validator openapi.yaml
```

Validation result:

```text
openapi.yaml: OK
```

## Design Limitations

This project is intended for local development and demonstrates REST API design, backend reliability and database integrity.

- Natural-language processing is rule-based rather than powered by an external LLM.
- Monthly recurrence is stored as metadata; automatic scheduling is not implemented.
- Idempotency keys are stored in memory and reset when the server restarts. They are not shared across multiple processes.
- Production authentication, authorization and deployment are outside the current scope.

Persistent idempotency storage, authentication and advanced natural-language processing would be valuable next steps for a production version.

Environment files, virtual environments and local development files are excluded from version control.

## Author

**Khushi Tyagi**

[GitHub Profile](https://github.com/khushityaagi)

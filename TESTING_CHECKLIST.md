
# Task Manager API - Testing Checklist

## 1. Testing Overview

This checklist was generated with AI assistance and reviewed against
the project requirements.

Testing methods:
- Django REST Framework Browsable API
- PowerShell HTTP requests
- PostgreSQL database verification
- Django automated unit and API tests
- VS Code Python debugger
- Postman collection

## 2. CRUD Operations

- [x] Create a task using POST.
- [x] Retrieve all tasks using GET.
- [x] Retrieve a specific task by ID.
- [x] Update a task using PUT.
- [x] Partially update a task using PATCH.
- [x] Delete a task using DELETE.
- [x] Verify HTTP 404 for a nonexistent task.

## 3. Input Validation

- [x] Reject empty title.
- [x] Reject empty description.
- [x] Reject incorrect boolean values.
- [x] Reject impossible dates.
- [x] Reject incorrect date formats.
- [x] Reject invalid priority values.
- [x] Reject malformed JSON.
- [x] Accept valid task data.
- [x] Verify consistent JSON error structure.

## 4. Natural-Language Task Creation

- [x] Extract task title from natural-language text.
- [x] Calculate tomorrow's date correctly.
- [x] Handle monthly recurrence.
- [x] Reject empty input text.
- [x] Handle parser exceptions.
- [x] Reject invalid parser output with HTTP 502.
- [x] Verify that invalid generated tasks are not saved.
- [x] Reject incorrect parser output types.
- [x] Inspect generated parser data using debugger.

## 5. Subtasks and Automatic Breakdown

- [x] Create a subtask under a parent task.
- [x] Retrieve subtasks belonging to a parent.
- [x] Generate subtasks automatically.
- [x] Prevent nested subtasks.
- [x] Prevent automatic breakdown of a subtask.
- [x] Verify cascading deletion.
- [x] Verify cascading deletion directly in PostgreSQL.
- [x] Validate all generated subtasks before saving.
- [x] Prevent partial saves when breakdown output is invalid.
- [x] Inspect generated subtasks using debugger.

## 6. Idempotency

- [x] Create a task with an Idempotency-Key.
- [x] Retry with the same key and request body.
- [x] Return the original response without duplicate creation.
- [x] Return HTTP 422 for the same key with a different body.
- [x] Verify natural-language creation idempotency.
- [x] Verify automatic breakdown idempotency.
- [x] Confirm failed requests do not consume the key.
- [x] Verify the parser is called only once during retries.
- [x] Verify duplicate prevention directly in PostgreSQL.

## 7. Filtering, Search and Pagination

- [x] Return a maximum of 10 tasks per page.
- [x] Retrieve the second page.
- [x] Filter completed tasks.
- [x] Filter high-priority tasks.
- [x] Search by task title.
- [x] Search by task description.
- [x] Order tasks by newest creation date.
- [x] Retrieve tasks using the custom priority endpoint.
- [x] Reject an invalid priority level with HTTP 400.
- [x] Combine filtering, search, ordering and pagination.

## 8. Automated Test Results

Command:

    python manage.py test tasks -v 2

| Test | Result |
|---|---|
| test_impossible_date | PASS |
| test_invalid_breakdown | PASS |
| test_invalid_parser_output | PASS |
| test_nested_subtask | PASS |
| test_parser_idempotency | PASS |
| test_unknown_task | PASS |
| test_wrong_parser_type | PASS |

Total tests: 7
Passed: 7
Failed: 0

## 9. Manual Invalid Parser Simulation

The parser was temporarily modified to return an empty title.

Actual results:

- Database records before request: 19
- HTTP response status: 502
- Error code: PARSER_INVALID_OUTPUT
- Validation issue: title must not be empty
- Database records after request: 19
- Invalid records created: 0

The original parser implementation was restored after testing.

## 10. Debugger Evidence

Breakpoints were added to the return statements of both
natural-language functions.

### Parser Inspection

Input: Remind me to pay rent tomorrow

Observed output:
- Title: Pay rent
- Description: Remind me to pay rent tomorrow
- Due date: 2026-11-29
- Reference date: 2026-11-28

Evidence:

[Parser debug inspection](evidence/01_parser_debug_inspection.png)

### Breakdown Inspection

Parent description: Review notes and practice questions

Observed output:
- Subtask 1: Review notes
- Subtask 2: Practice questions
- Completed: False
- Priority: medium
- Number of generated subtasks: 2

Evidence:

[Breakdown debug inspection](evidence/02_breakdown_debug_inspection.png)

## 11. Critical Review of AI-Generated Checklist

The initial checklist focused on standard CRUD operations,
validation and successful API responses.

Additional edge cases were identified during review:

| Missing or insufficient test | Improvement |
|---|---|
| Incorrect parser output type | Added automated test |
| Empty parser-generated title | Added automated and manual tests |
| Duplicate parser execution | Added function call-count assertion |
| Partially valid breakdown output | Added zero-partial-save test |
| Nested subtasks | Added rejection test |
| Failed idempotent request | Tested reuse of key after correction |
| Database-level duplicate prevention | Verified through PostgreSQL |
| Combined query parameters | Added combined pagination and filter test |
| Cascading deletion | Verified through PostgreSQL |

These additions improve API reliability and data integrity.

## 12. Known Limitations

- Idempotency storage is in memory and resets when the server restarts.
- Natural-language processing uses a rule-based implementation.
- Monthly recurrence is stored as metadata; automatic recurring
  task scheduling is not implemented.
- The Django development server is intended for local development.
- Production authentication and deployment are outside the
  current assignment scope.

## 13. Final Submission Checklist

- [x] Backend implementation completed.
- [x] Database integration completed.
- [x] Manual API tests completed.
- [x] Seven automated tests passed.
- [x] Invalid parser simulation completed.
- [x] Debugger inspection completed.
- [x] Testing checklist reviewed.
- [x] Postman collection created.
- [x] Postman collection executed.
- [x] README documentation completed.
- [x] OpenAPI specification completed.
- [ ] GitHub repository updated.
- [ ] Final repository verification completed.

## 14. Postman Collection Execution Results

Collection: Task Manager API - Assignment Tests

Collection file:
[Task_Manager_API.postman_collection.json](Task_Manager_API.postman_collection.json)

Execution date: November 28, 2026

| Metric | Result |
|---|---|
| API requests executed | 61 |
| Total test assertions | 131 |
| Passed assertions | 131 |
| Failed assertions | 0 |
| Skipped assertions | 0 |
| Execution errors | 0 |
| Success rate | 100% |
| Execution duration | 6.843 seconds |
| Average response time | 29 ms |

All Postman requests were executed successfully against
the local Django server connected to PostgreSQL.

The collection verified CRUD operations, input validation,
natural-language creation, subtasks, automatic breakdown,
idempotency, filtering, searching, ordering and pagination.

Expected HTTP 400, 404, 422 and 502 responses were
verified as successful negative test cases.

Evidence:

[Postman test results](evidence/03_postman_test_results.png)

## 15. Final Testing Summary

- Django automated tests: 7/7 passed.
- Postman assertions: 131/131 passed.
- Database duplicate prevention: Verified.
- Cascading deletion: Verified.
- Invalid parser output protection: Verified.
- Invalid breakdown atomicity: Verified.
- Parser and breakdown debugger inspections: Completed.

All planned testing has been completed successfully.


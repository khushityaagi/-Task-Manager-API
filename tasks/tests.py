from unittest.mock import patch

from rest_framework.test import APITestCase

from .models import Task
from .idempotency import idempotency_store


class TaskAPITests(APITestCase):

    def setUp(self):
        idempotency_store.clear()
        self.url = "/api/tasks/"

    def tearDown(self):
        idempotency_store.clear()

    # Test empty title returned by parser
    @patch("tasks.ai.parse_task_text")
    def test_invalid_parser_output(self, mock_parser):

        mock_parser.return_value = {
            "title": "",
            "description": "Invalid parser output",
            "due_date": None
        }

        before = Task.objects.count()

        response = self.client.post(
            self.url + "from-text/",
            {"text": "Test parser"},
            format="json"
        )

        self.assertEqual(response.status_code, 502)
        self.assertEqual(Task.objects.count(), before)

    # Test wrong parser output type
    @patch("tasks.ai.parse_task_text")
    def test_wrong_parser_type(self, mock_parser):

        mock_parser.return_value = ["Invalid output"]

        before = Task.objects.count()

        response = self.client.post(
            self.url + "from-text/",
            {"text": "Test parser"},
            format="json"
        )

        self.assertEqual(response.status_code, 502)
        self.assertEqual(Task.objects.count(), before)

    # Verify parser is not called again during retries
    @patch("tasks.ai.parse_task_text")
    def test_parser_idempotency(self, mock_parser):

        mock_parser.return_value = {
            "title": "Pay rent",
            "description": "Monthly rent",
            "due_date": None
        }

        body = {"text": "Pay rent"}

        first = self.client.post(
            self.url + "from-text/",
            body,
            format="json",
            HTTP_IDEMPOTENCY_KEY="parser-test"
        )

        second = self.client.post(
            self.url + "from-text/",
            body,
            format="json",
            HTTP_IDEMPOTENCY_KEY="parser-test"
        )

        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)
        self.assertEqual(first.data, second.data)
        self.assertEqual(Task.objects.count(), 1)

        mock_parser.assert_called_once()

    # Verify all-or-nothing breakdown
    @patch("tasks.ai.break_down_task")
    def test_invalid_breakdown(self, mock_breakdown):

        parent = Task.objects.create(
            title="Prepare interview",
            description="Practice DSA and Python"
        )

        mock_breakdown.return_value = [
            {
                "title": "Practice DSA",
                "description": "Valid subtask"
            },
            {
                "title": "",
                "description": "Invalid subtask"
            }
        ]

        response = self.client.post(
            f"{self.url}{parent.id}/breakdown/",
            {},
            format="json"
        )

        self.assertEqual(response.status_code, 502)
        self.assertEqual(parent.subtasks.count(), 0)

    # Test impossible date
    def test_impossible_date(self):

        response = self.client.post(
            self.url,
            {
                "title": "Test date",
                "description": "Invalid date",
                "due_date": "2026-02-30"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Task.objects.count(), 0)

    # Test unknown task ID
    def test_unknown_task(self):

        response = self.client.get(
            self.url + "99999/"
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.data["error"]["code"],
            "NOT_FOUND"
        )

    # Test nested subtasks
    def test_nested_subtask(self):

        parent = Task.objects.create(
            title="Parent",
            description="Parent task"
        )

        child = Task.objects.create(
            title="Child",
            description="Child task",
            parent=parent
        )

        response = self.client.post(
            f"{self.url}{child.id}/subtasks/",
            {
                "title": "Nested child",
                "description": "Invalid nested task"
            },
            format="json"
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(child.subtasks.count(), 0)
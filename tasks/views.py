from datetime import date

from django.db import transaction
from django.http import Http404
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import viewsets, filters
from rest_framework.response import Response
from rest_framework.decorators import action

from . import ai
from .models import Task
from .serializers import TaskSerializer
from .errors import error_response, format_serializer_errors
from .idempotency import idempotent


class TaskViewSet(viewsets.ModelViewSet):

    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    # Filtering, search and ordering
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter
    ]

    filterset_fields = ['completed', 'priority']

    search_fields = ['title', 'description']

    ordering_fields = ['created_at']

    ordering = ['-created_at', '-id']

    # Apply filters only to list endpoints
    def filter_queryset(self, queryset):

        if self.action in ['list', 'priority']:
            return super().filter_queryset(queryset)

        return queryset

    # POST - Create task
    @idempotent
    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                format_serializer_errors(serializer.errors),
                400
            )

        serializer.save()

        return Response(serializer.data, status=201)

    # GET - Retrieve specific task
    def retrieve(self, request, *args, **kwargs):

        try:
            task = self.get_object()

        except Http404:
            return self.task_not_found()

        serializer = self.get_serializer(task)

        return Response(serializer.data)

    # PUT / PATCH - Update task
    def update(self, request, *args, **kwargs):

        try:
            task = self.get_object()

        except Http404:
            return self.task_not_found()

        partial = kwargs.pop('partial', False)

        serializer = self.get_serializer(
            task,
            data=request.data,
            partial=partial
        )

        if not serializer.is_valid():
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                format_serializer_errors(serializer.errors),
                400
            )

        serializer.save()

        return Response(serializer.data)

    # DELETE - Delete task
    def destroy(self, request, *args, **kwargs):

        try:
            task = self.get_object()

        except Http404:
            return self.task_not_found()

        task.delete()

        return Response(status=204)

    # Reusable 404 error
    def task_not_found(self):

        return error_response(
            "NOT_FOUND",
            "Task not found",
            [],
            404
        )

    # POST - Natural-language task creation
    @action(detail=False, methods=['post'], url_path='from-text')
    @idempotent
    def from_text(self, request):

        text = (
            request.data.get('text')
            if isinstance(request.data, dict)
            else None
        )

        if not isinstance(text, str) or not text.strip():
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                [{"field": "text",
                  "issue": "must be a non-empty string"}],
                400
            )

        try:
            parsed_data = ai.parse_task_text(text, date.today())

        except Exception:
            return error_response(
                "PARSER_ERROR",
                "Failed to parse task text",
                [],
                502
            )

        if not isinstance(parsed_data, dict):
            return error_response(
                "PARSER_INVALID_OUTPUT",
                "Parser returned invalid data",
                [{"field": "parser",
                  "issue": "must return a dictionary"}],
                502
            )

        serializer = self.get_serializer(data=parsed_data)

        if not serializer.is_valid():
            return error_response(
                "PARSER_INVALID_OUTPUT",
                "Parser returned invalid data",
                format_serializer_errors(serializer.errors),
                502
            )

        serializer.save()

        return Response(serializer.data, status=201)

    # GET / POST - Subtasks
    @action(detail=True, methods=['get', 'post'])
    def subtasks(self, request, pk=None):

        try:
            task = self.get_object()

        except Http404:
            return self.task_not_found()

        if request.method == 'GET':

            subtasks = task.subtasks.all()

            serializer = self.get_serializer(
                subtasks,
                many=True
            )

            return Response(serializer.data, status=200)

        if task.parent_id is not None:
            return error_response(
                "VALIDATION_ERROR",
                "A subtask cannot have subtasks",
                [{"field": "parent",
                  "issue": "Nested subtasks are not allowed"}],
                400
            )

        if not isinstance(request.data, dict):
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                [{"field": "body",
                  "issue": "must be a JSON object"}],
                400
            )

        data = request.data.copy()
        data['parent'] = task.id

        serializer = self.get_serializer(data=data)

        if not serializer.is_valid():
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                format_serializer_errors(serializer.errors),
                400
            )

        serializer.save()

        return Response(serializer.data, status=201)

    # POST - Automatic task breakdown
    @action(detail=True, methods=['post'])
    @idempotent
    def breakdown(self, request, pk=None):

        try:
            task = self.get_object()

        except Http404:
            return self.task_not_found()

        if task.parent_id is not None:
            return error_response(
                "VALIDATION_ERROR",
                "A subtask cannot be broken down",
                [],
                400
            )

        try:
            generated_tasks = ai.break_down_task(task)

        except Exception:
            return error_response(
                "BREAKDOWN_ERROR",
                "Failed to break down task",
                [],
                502
            )

        if not isinstance(generated_tasks, list):
            return error_response(
                "BREAKDOWN_INVALID_OUTPUT",
                "Breakdown must return a list",
                [],
                502
            )

        validated_serializers = []

        for item in generated_tasks:

            if not isinstance(item, dict):
                return error_response(
                    "BREAKDOWN_INVALID_OUTPUT",
                    "Each subtask must be a dictionary",
                    [],
                    502
                )

            data = item.copy()
            data['parent'] = task.id

            serializer = self.get_serializer(data=data)

            if not serializer.is_valid():
                return error_response(
                    "BREAKDOWN_INVALID_OUTPUT",
                    "Breakdown returned invalid data",
                    format_serializer_errors(serializer.errors),
                    502
                )

            validated_serializers.append(serializer)

        with transaction.atomic():

            created_tasks = []

            for serializer in validated_serializers:
                created_tasks.append(serializer.save())

        serializer = self.get_serializer(
            created_tasks,
            many=True
        )

        return Response(serializer.data, status=201)

    # GET - Tasks by priority level
    @action(
        detail=False,
        methods=['get'],
        url_path=r'priority/(?P<level>[^/.]+)'
    )
    def priority(self, request, level=None):

        if level not in ['low', 'medium', 'high']:
            return error_response(
                "VALIDATION_ERROR",
                "Invalid priority level",
                [{"field": "priority",
                  "issue": "must be low, medium or high"}],
                400
            )

        queryset = self.get_queryset().filter(
            priority=level
        )

        queryset = self.filter_queryset(queryset)

        page = self.paginate_queryset(queryset)

        if page is not None:

            serializer = self.get_serializer(
                page,
                many=True
            )

            return self.get_paginated_response(
                serializer.data
            )

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        return Response(serializer.data, status=200)
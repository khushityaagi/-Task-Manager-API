import re
from collections.abc import Mapping
from rest_framework import serializers
from .models import Task


class TaskSerializer(serializers.ModelSerializer):

    class Meta:
        model = Task

        fields = [
            'id',
            'title',
            'description',
            'completed',
            'due_date',
            'recurrence',
            'priority',
            'parent',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
        ]

        extra_kwargs = {
            'title': {
                'error_messages': {
                    'blank': 'must not be empty'
                }
            },
            'description': {
                'error_messages': {
                    'blank': 'must not be empty'
                }
            }
        }

    # Validate input types
    def to_internal_value(self, data):

        errors = {}

        if isinstance(data, Mapping):

            for field in ['title', 'description']:
                if field in data:
                    if not isinstance(data[field], str):
                        errors[field] = 'must be a string'

            if 'completed' in data:
                if not isinstance(data['completed'], bool):
                    errors['completed'] = 'must be a boolean'

            if 'due_date' in data:
                date = data['due_date']

                if date is not None:
                    if not isinstance(date, str) or not re.fullmatch(
                        r'[0-9]{4}-[0-9]{2}-[0-9]{2}', date
                    ):
                        errors['due_date'] = 'must be a YYYY-MM-DD date'

        if errors:
            raise serializers.ValidationError(errors)

        return super().to_internal_value(data)

    # Validate parent and subtask relationship
    def validate(self, attrs):

        parent = attrs.get(
            'parent',
            self.instance.parent if self.instance else None
        )

        if parent is not None:

            # Prevent a task from becoming its own parent
            if self.instance and parent.pk == self.instance.pk:
                raise serializers.ValidationError({
                    'parent': 'A task cannot be its own parent'
                })

            # Prevent nested subtasks
            if parent.parent is not None:
                raise serializers.ValidationError({
                    'parent': 'A subtask cannot have subtasks'
                })

            # Prevent a parent task from becoming a subtask
            if self.instance and self.instance.subtasks.exists():
                raise serializers.ValidationError({
                    'parent': 'A task with subtasks cannot become a subtask'
                })

        return attrs
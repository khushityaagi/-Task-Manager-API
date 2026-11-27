from django.db import models


class Task(models.Model):

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    title = models.CharField(max_length=255)

    description = models.TextField()

    completed = models.BooleanField(default=False)

    due_date = models.DateField(null=True, blank=True)

    recurrence = models.CharField(
    max_length=20,
    choices=[('monthly', 'Monthly')],
    null=True,
    blank=True
)

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='medium'
    )

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='subtasks',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
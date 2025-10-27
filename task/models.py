from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, db_index=True)

    def __str__(self):
        return self.name

class Task(models.Model):

    STATUS_CHOICES = [
        ('todo', 'To Do'),
        ('in_progress', 'In Progress'),
        ('review', 'In Review'),
        ('done', 'Done'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    title = models.CharField(max_length=255, db_index=True)
    description = models.TextField(blank=True)
    tags = models.ManyToManyField(Tag, blank=True, related_name="tasks")
    assigned_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE, related_name='assigned_by')
    assigned_to = models.ManyToManyField(User, related_name='assigned_tasks', blank=True)
    status = models.CharField(max_length=20, choices= STATUS_CHOICES, default='todo', db_index=True)
    priority = models.CharField(max_length=20, choices= PRIORITY_CHOICES, default='medium', db_index=True)
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.status})"

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["priority"]),
            models.Index(fields=["due_date"]),
        ]

    def get_tags_list(self):
        return [tag.name for tag in self.tags.all()]

    def get_assigned_usernames(self):
        return [user.username for user in self.assigned_to.all()]
from django.db import models
from django.contrib.auth import get_user_model
from task.models import Task

User = get_user_model()

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']


class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activity_log')
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='task')
    activity = models.TextField(max_length=255, null=False)
    timestamp = models.DateTimeField(auto_now_add=True)
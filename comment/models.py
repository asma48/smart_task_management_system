from django.db import models
from django.contrib.auth import get_user_model
from task.models import Task

User = get_user_model()

class Comment(models.Model):
    comment_text = models.TextField(null=False, blank=False)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    commented_by = models.ForeignKey(User, on_delete= models.CASCADE, related_name= 'comment_made')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

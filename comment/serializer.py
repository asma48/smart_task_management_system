from .models import Comment
from rest_framework import serializers
from django.contrib.auth import get_user_model
from notification.models import ActivityLog
from notification.tasks import send_email_notification, send_realtime_notification

User = get_user_model()

class CommentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Comment
        fields = ['comment_text', 'task', 'commented_by']
        read_only_fields = ['commented_by'] 

    def create(self, validated_data):

        request = self.context.get('request')
        comment_by = request.user
        comment = Comment.objects.create(commented_by=comment_by, **validated_data)
        task = validated_data['task']
        assigned_to = [user.id for user in task.assigned_to.all() if user.id != comment_by.id]

        if assigned_to:
            send_realtime_notification.delay(
                    assigned_to, 
                    {"Notification": "New Comment", 
                     "task_title": task.title,
                     "comment_by": comment_by.username,
                     "comment": validated_data['comment_text']
                     })

        ActivityLog.objects.create(
                user= comment_by,
                task=comment.task,
                activity=f"Comment on  Task {comment.task.title}"
            )
        return comment
    
    # def update(self, instance, validated_data):

    #     for attr, val in validated_data.items():
    #         setattr(instance, attr, val)
    #     instance.save()

    #     comment = validated_data['comment_text']
    #     comment_by = validated_data['commented_by']
    #     task = validated_data['task']
    #     assigned_to = [user.id for user in task.assigned_to.all() if user.id != comment_by.id]

    #     if assigned_to:
    #         send_realtime_notification.delay(
    #                 assigned_to, 
    #                 {"Notification": "New Comment", 
    #                  "task_title": task.title,
    #                  "comment_by": comment_by,
    #                  "comment": comment
    #                  })
    #     return instance
 
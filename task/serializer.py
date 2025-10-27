from .models import Task
from rest_framework import serializers
from django.contrib.auth import get_user_model
from notification.tasks import send_email_notification, send_realtime_notification
from notification.models import ActivityLog

User = get_user_model()

class TaskSerializer(serializers.ModelSerializer):
    assigned_to = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.all()
    )

    class Meta:
        model = Task
        fields = ['title', 'description', 'tags', 'assigned_by', 'assigned_to', 'status', 'priority', 'due_date']

    def create(self, validated_data):

        request = self.context.get("request")  
        assigned_by = request.user  
        assigned_users = validated_data.pop('assigned_to', [])
        tags = validated_data.pop('tags', [])
        task = Task.objects.create(assigned_by=assigned_by, **validated_data)
        task.assigned_to.add(assigned_by)
        task.assigned_to.set(assigned_users)
        task.tags.set(tags)

        user_ids = [user.id for user in assigned_users]
        send_realtime_notification.delay(
            user_ids, 
                {"title": "New Task Assigned", "task_title": task.title}
                )
        send_email_notification.delay(
                user_ids,
                "New Task Assigned",
                f"""
                You have been assigned a new task: {task.title}
                
                Description: {task.description}
                Priority: {task.priority}
                Status: {task.status}
                Due Date: {task.due_date}
                """
            )

        return task

    
    def update(self, instance, validated_data):
        old_assignees = set(instance.assigned_to.all())
        assigned_users = validated_data.pop('assigned_to', [])
        tags = validated_data.pop('tags', [])
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        if assigned_users:
            instance.assigned_to.set(assigned_users)

        if tags:
            instance.tags.set(tags)
        
        new_assignees = set(instance.assigned_to.all())
        added_assignees = new_assignees-old_assignees
        existing_assignees = new_assignees-added_assignees

        if added_assignees:
            new_user_ids = [user.id for user in added_assignees]

            send_realtime_notification.delay(
                new_user_ids, 
                {"title": "New Task Assigned", "task_title": instance.title}
                )

            send_email_notification.delay(
                    new_user_ids,
                    "New Task Assigned",
                    f"""
                    You have been assigned a new task: {instance.title}
                    
                    Description: {instance.description}
                    Priority: {instance.priority}
                    Status: {instance.status}
                    Due Date: {instance.due_date}
                    """
                )
            

        if existing_assignees:
            old_assignee_ids = [user.id for user in existing_assignees]

            send_realtime_notification.delay(
                new_user_ids, 
                {"title": "Task Updated", "task_title": instance.title}
                )


            send_email_notification.delay(
                old_assignee_ids,
                "Task Updated",
                f"""
                The task '{instance.title}' has been updated.

                Description: {instance.description}
                Priority: {instance.priority}
                Status: {instance.status}
                Due Date: {instance.due_date}
                """
            )
        return instance
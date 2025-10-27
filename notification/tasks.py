from datetime import timedelta
from celery import shared_task
from django.contrib.auth import get_user_model
from django.conf import settings
from .models import Notification
from django.core.mail import send_mail
from django.utils import timezone
from task.models import Task
from django.core.management import call_command
from celery import shared_task
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync



User = get_user_model()

@shared_task
def send_email_notification(user_ids, subject, message):
    try:
        users = User.objects.filter(id__in=user_ids)

        if not users.exists():
            return {"status": "error", "message": "No valid users found"}

        recipient_list = [user.email for user in users if user.email]

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )

        notifications = [
        Notification(user=user, title=subject, message=message)
        for user in users]
        Notification.objects.bulk_create(notifications)

        return {"status": "success", "sent_to": recipient_list}

    except User.DoesNotExist:
        return {"status": "error", "message": "No valid users found"}
    

@shared_task
def send_daily_summary():
    today = timezone.localdate()

    for user in User.objects.all():

        new_tasks = Task.objects.filter(assigned_to = user, created_at__date = today)
        updated_tasks = Task.objects.filter(assigned_to = user, updated_at__date = today, created_at__date__lt = today)
        due_tasks = Task.objects.filter(assigned_to = user, due_date__date = today)

        if not new_tasks.exists() and not updated_tasks.exists() and not due_tasks.exists():
            continue
            
        msg = f"Daily Task Summary - {today.strftime('%d %b %Y')}\n\n"

        if new_tasks:
            msg += "Newly Assigned Tasks:\n"
            for t in new_tasks:
                msg += f"- {t.title} | Priority: {t.priority} | Status: {t.status} | Due: {t.due_date}\n"
            msg += "\n"

        if updated_tasks:
            msg += "Updated Tasks:\n"
            for t in updated_tasks:
                msg += f"- {t.title} | Status: {t.status} | Priority: {t.priority}\n"
            msg += "\n"

        if due_tasks:
            msg += "Tasks Due Today:\n"
            for t in due_tasks:
                msg += f"- {t.title} | Status: {t.status} | Priority: {t.priority}\n"
            msg += "\n"

        send_mail(
            subject=f"Daily Task Summary - {today.strftime('%d %b %Y')}",
            message=msg,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )


@shared_task
def cleanup_notification():

    date = timezone.now() - timedelta(days=30)
    Notification.objects.filter(created_at__lt = date).delete()
    return "Notification Cleanup Completed"
    

@shared_task
def upcomming_deadline():
    today = timezone.now()
    tomorrow = today + timezone.timedelta(days=1)

    tasks = Task.objects.filter(due_date__range=[today, tomorrow])
    for task in tasks:
        for user in task.assigned_to.all():
            
            msg =  f"""Hi {user.username},

                    Reminder: Your task '{task.title}' is due soon!
                    
                    Priority: {task.priority}
                    Status: {task.status}
                    Due Date: {task.due_date.strftime('%Y-%m-%d %H:%M')}

                    Please make sure to complete it on time.
                    """
            send_mail(
                subject=f"Task Reminder: '{task.title}' is due soon",
                message=msg,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email], 
                fail_silently=False,
            )

@shared_task
def send_realtime_notification(user_ids, message):
    channel_layer = get_channel_layer()
    for user_id in user_ids:
        async_to_sync(channel_layer.group_send)(
            f"user_{user_id}_notifications",
            {"type": "send_notification", "message": message}
        )

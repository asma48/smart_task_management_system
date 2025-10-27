from django.contrib import admin
from .models import Task, Tag

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'description', 'get_tags' ,'get_assigned_to', 'status', 'priority', 'due_date', 'created_at', 'updated_at']



    def get_tags(self, obj):
        return ", ".join([tag.name for tag in obj.tags.all()])
    get_tags.short_description = 'Tags'

    def get_assigned_to(self, obj):
        return ", ".join([str(user.id) for user in obj.assigned_to.all()])
    get_assigned_to.short_description = 'Assigned To'
    
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['name']
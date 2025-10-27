from django_elasticsearch_dsl import Document, Index, fields
from django_elasticsearch_dsl.registries import registry
from .models import Task

task_index = Index('tasks')

@registry.register_document
class TaskDocument(Document):
    tags = fields.TextField(attr='get_tags_list')
    assigned_to = fields.TextField(attr='get_assigned_usernames')

    status = fields.KeywordField()
    priority = fields.KeywordField()
    
    class Index:
        name = 'tasks'

    class Django:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'created_at',
            'due_date',
            'updated_at',
        ]        
from django.urls import path
from task.views import TaskView, TaskSearch, Mytasks

urlpatterns = [
    path('', TaskView.as_view(), name= 'task'),
    path('<int:id>/', TaskView.as_view(), name= 'task'),
    path('search/', TaskSearch.as_view(), name= 'task-search'),
    path('mytasks/', Mytasks.as_view(), name= 'my-tasks'),
]
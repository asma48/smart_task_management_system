from .models import Task
from rest_framework import status
from elasticsearch_dsl import Q, A
from .documents import TaskDocument
from .serializer import TaskSerializer
from rest_framework.views import APIView
from notification.models import ActivityLog
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication, BasicAuthentication



User = get_user_model()

class TaskView(APIView):
    authentication_classes = [SessionAuthentication, BasicAuthentication]
    permission_classes = [IsAuthenticated]
    def post(self, request):
        

        serialize_task = TaskSerializer(data = request.data, context={"request": request})

        if serialize_task.is_valid():
            task = serialize_task.save()
            ActivityLog.objects.create(
            user = request.user,
            task = task, 
            activity = 'New Task Created')

            return Response({
                "message": "Task created successfully",
                "data": serialize_task.data
            }, status=status.HTTP_200_OK)
        
        return Response({
            "message": serialize_task.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    def put(self, request, id = None):
        try:
            task = Task.objects.get(id= id)
        except Task.DoesNotExist:
            return Response({
                    "message": "Task not found"
                }, status=status.HTTP_404_NOT_FOUND)
        
        serialize_task = TaskSerializer(task, data= request.data, partial=True)
        if serialize_task.is_valid():
            updated_task = serialize_task.save()

            ActivityLog.objects.create(
                user=request.user,
                task=updated_task,
                activity="Task Updated"
            )
            return Response({
                "message": "Task update successfully",
                "data": serialize_task.data
            }, status=status.HTTP_200_OK)
        return Response({
            "message": serialize_task.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request,  id = None):
        try:
            task = Task.objects.get(id= id)
            serialize_task = TaskSerializer(task)

            return Response({
                    "message": "Task fetch successfully",
                    "data": serialize_task.data
                }, status=status.HTTP_200_OK) 

        except Task.DoesNotExist:
            return Response({
                    "message": "Task not found"
                }, status=status.HTTP_404_NOT_FOUND)
        

    def delete(self, request, id = None):
        try:
            task = Task.objects.get(id= id)
        except Task.DoesNotExist:
            return Response({
                    "message": "Task not found"
                }, status=status.HTTP_404_NOT_FOUND)    
        task.delete()
        return Response({
                "message": "Task Delete successfully",
            }, status=status.HTTP_200_OK)

class Mytasks(APIView):
    permission_classes = [IsAuthenticated] 

    def get(self, request):

        tasks = Task.objects.filter(assigned_to__id=request.user.id)

        if not tasks.exists():
            return Response(data={
                "message" : "No Tasks Assigned To You"
                }, status= status.HTTP_404_NOT_FOUND)
        

        serialized_task = TaskSerializer(tasks, many = True)
        return Response(data={
            "message" : "Tasks Assigned To You",
            "Tasks" : serialized_task.data
        })


class TaskSearch(APIView):
    def get(self, request):
        query = request.query_params.get('q', '')
        tag = request.query_params.get('tag', '')
        priority = request.query_params.get('priority', '')
        date_from = request.query_params.get('from', '')
        date_to = request.query_params.get('to', '')

        s = TaskDocument.search()
        if query:
            q = Q("multi_match", query= query, fields = ['title', 'description'], fuzziness = "AUTO")

        s = s.query(q)

        if tag:
            s = s.filter('term', tags = tag)

        if priority:
            s = s.filter('term', priority = priority)
        
        if date_from and date_to:
            s = s.filter('range', due_date = {'gte': date_from, 'lte': date_to})


        s.aggs.bucket('status_count', A('terms', field='status'))
        s.aggs.bucket('priority_count', A('terms', field='priority'))

        response = s.execute()

        results = []
        for task in response:
            results.append(
                {
                    "id": task.id,
                    "title": task.title,
                    "description": task.description,
                    "status": task.status,
                    "priority": task.priority,
                    "tags": list(getattr(task, 'tags', [])),
                    "due_date": task.due_date,
                }
            )

        stats = {
            "status_counts": {bucket.key: bucket.doc_count for bucket in response.aggregations.status_count.buckets},
            "priority_counts": {bucket.key: bucket.doc_count for bucket in response.aggregations.priority_count.buckets},
        }

        return Response(data ={ 
            "message": "List of search task",
            "results": results,
            "stats": stats,
        }, status=status.HTTP_200_OK)

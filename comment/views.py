from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from .serializer import CommentSerializer
from rest_framework.response import Response
from notification.models import ActivityLog


User = get_user_model()

class CommentView(APIView):
    def post(self, request):

        serialized_comment = CommentSerializer(data = request.data, context = {"request": request})
        if serialized_comment.is_valid():
            serialized_comment.save()

            return Response(data={
            "message": "Comment Created Successfully",
            "Comment": serialized_comment.data
            })

        return Response({
            "message": "Validation Failed",
            "errors": serialized_comment.errors
        }, status=400)

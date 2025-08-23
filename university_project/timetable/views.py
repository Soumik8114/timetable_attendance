from django.shortcuts import render

# Create your views here.
# in timetable/views.py
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .tasks import generate_timetable_task

class GenerateTimetableView(APIView):
    def post(self, request, *args, **kwargs):
        """
        This endpoint accepts the request and triggers the GA to run in the background.
        """
        # Trigger the Celery task
        generate_timetable_task.delay()

        # Immediately return a 202 Accepted response [cite: 390]
        response_data = {
            "message": "Timetable generation has been accepted and is running in the background."
        }
        return Response(response_data, status=status.HTTP_202_ACCEPTED)

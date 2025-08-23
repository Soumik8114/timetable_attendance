# attendance/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('mark/', views.mark_attendance, name='mark_attendance'),
    path('view/', views.view_attendance_student, name='view_attendance_student'),
]
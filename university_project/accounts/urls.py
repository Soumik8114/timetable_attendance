# accounts/urls.py

from django.urls import path
from . import views

urlpatterns = [
    # Auth views
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard views
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/student/', views.student_dashboard, name='student_dashboard'),
    path('dashboard/faculty/', views.faculty_dashboard, name='faculty_dashboard'),

    # Timetable view
    path('timetable/', views.timetable_view, name='timetable'),

    # Generate Timetable view
    path('generate-timetable/', views.generate_timetable, name='generate_timetable'),

    # Faculty attendance view
    path('faculty/attendance/', views.faculty_attendance_view, name='faculty_attendance'),
]

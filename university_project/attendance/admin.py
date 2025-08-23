from django.contrib import admin

# attendance/admin.py

from django.contrib import admin
from .models import Subject, Attendance

admin.site.register(Subject)
admin.site.register(Attendance)
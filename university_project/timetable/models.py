# in timetable/models.py
from django.db import models

class Teacher(models.Model):
    name = models.CharField(max_length=255)
    # Storing availability as JSON is flexible [cite: 587, 588]
    availability = models.JSONField(default=dict)

class Room(models.Model):
    name = models.CharField(max_length=100, unique=True)
    capacity = models.PositiveIntegerField()
    # Storing features as a comma-separated string or JSON
    features = models.JSONField(default=list)

class Course(models.Model):
    name = models.CharField(max_length=255)
    teachers = models.ManyToManyField(Teacher, related_name='courses')
    required_features = models.JSONField(default=list)

class StudentGroup(models.Model):
    name = models.CharField(max_length=100, unique=True)
    student_count = models.PositiveIntegerField()
    courses = models.ManyToManyField(Course, related_name='student_groups')

# This table will store the final generated timetable [cite: 650]
class TimetableEvent(models.Model):
    timetable_run_id = models.CharField(max_length=100) # To group results from a single run
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    student_group = models.ForeignKey(StudentGroup, on_delete=models.CASCADE)
    day_of_week = models.CharField(max_length=10)
    start_time = models.TimeField()
    end_time = models.TimeField()
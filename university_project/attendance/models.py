from django.db import models
from accounts.models import User # Import our custom User model

class Subject(models.Model):
    """
    Model to store subjects or classes.
    """
    name = models.CharField(max_length=100)
    eligible_faculty = models.ManyToManyField(User, limit_choices_to={'role': User.Role.FACULTY}, blank=True)

    def __str__(self):
        return self.name

class Attendance(models.Model):
    """
    Model to store attendance records.
    """
    STATUS_CHOICES = [
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='student_attendances')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    faculty = models.ForeignKey(User, on_delete=models.CASCADE, related_name='faculty_attendances')
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    class Meta:
        # Ensures a student's attendance is recorded only once per subject per day
        unique_together = ('student', 'subject', 'date')

    def __str__(self):
        return f"{self.student.username} - {self.subject.name} on {self.date}: {self.status}"
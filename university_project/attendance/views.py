from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Subject, Attendance
from accounts.models import User

@login_required
def mark_attendance(request):
    """
    View for faculty to mark attendance for students in a subject.
    """
    # Role-based access control
    if request.user.role != User.Role.FACULTY:
        return redirect('login') # Or an error page

    faculty = request.user
    subjects = Subject.objects.all() # In a real app, you'd filter by subjects taught by the faculty
    students = User.objects.filter(role=User.Role.STUDENT)

    if request.method == 'POST':
        subject_id = request.POST.get('subject')
        subject = Subject.objects.get(id=subject_id)
        
        for student in students:
            status = request.POST.get(f'status_{student.id}')
            if status:
                # Use update_or_create to avoid duplicate entries
                Attendance.objects.update_or_create(
                    student=student,
                    subject=subject,
                    date=timezone.now().date(),
                    defaults={'status': status, 'faculty': faculty}
                )
        return redirect('faculty_dashboard') # Redirect after submission

    context = {
        'subjects': subjects,
        'students': students,
        'today': timezone.now().date(),
    }
    return render(request, 'attendance/mark_attendance.html', context)


@login_required
def view_attendance_student(request):
    """
    View for students to check their own attendance record.
    """
    # Role-based access control
    if request.user.role != User.Role.STUDENT:
        return redirect('login') # Or an error page

    student = request.user
    attendances = Attendance.objects.filter(student=student).order_by('-date', 'subject__name')

    context = {
        'attendances': attendances,
    }
    return render(request, 'attendance/view_attendance_student.html', context)
# timetable/admin.py

from django.contrib import admin
from .models import Teacher, Room, Course, StudentGroup, TimetableEvent
'''from django.contrib import messages
from django.urls import path
from django.shortcuts import render
from django.http import HttpResponseRedirect, JsonResponse
from django.template.response import TemplateResponse
from .generator import generate_timetable
from attendance.models import Subject
from accounts.models import User'''

admin.site.register(Teacher)
admin.site.register(Room)
admin.site.register(Course)
admin.site.register(StudentGroup)
admin.site.register(TimetableEvent)

'''@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'capacity')
    search_fields = ('name',)
    ordering = ('name',)

@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ('day', 'start_time', 'end_time')
    list_filter = ('day',)
    ordering = ('day', 'start_time')

@admin.register(ClassAssignment)
class ClassAssignmentAdmin(admin.ModelAdmin):
    list_display = ('subject', 'faculty', 'room', 'timeslot', 'get_day', 'get_time_range')
    list_filter = ('room', 'faculty', 'timeslot__day', 'subject')
    search_fields = ('subject__name', 'faculty__username', 'faculty__first_name', 'faculty__last_name', 'room__name')
    ordering = ('timeslot__day', 'timeslot__start_time', 'room__name')
    
    def get_day(self, obj):
        return obj.timeslot.get_day_display()
    get_day.short_description = 'Day'
    get_day.admin_order_field = 'timeslot__day'
    
    def get_time_range(self, obj):
        return f"{obj.timeslot.start_time} - {obj.timeslot.end_time}"
    get_time_range.short_description = 'Time'
    get_time_range.admin_order_field = 'timeslot__start_time'
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('generate-timetable/', self.admin_site.admin_view(self.generate_timetable_view), name='generate-timetable'),
            path('check-prerequisites/', self.admin_site.admin_view(self.check_prerequisites_view), name='check-prerequisites'),
        ]
        return custom_urls + urls

    def check_prerequisites_view(self, request):
        """Check if all prerequisites for timetable generation are met"""
        rooms_count = Room.objects.count()
        timeslots_count = TimeSlot.objects.count()
        subjects_count = Subject.objects.count()
        faculty_count = User.objects.filter(role=User.Role.FACULTY).count()
        
        # Check for subjects with eligible faculty
        subjects_with_faculty = Subject.objects.filter(eligible_faculty__isnull=False).distinct().count()
        
        prerequisites = {
            'rooms': {'count': rooms_count, 'required': True, 'met': rooms_count > 0},
            'timeslots': {'count': timeslots_count, 'required': True, 'met': timeslots_count > 0},
            'subjects': {'count': subjects_count, 'required': True, 'met': subjects_count > 0},
            'faculty': {'count': faculty_count, 'required': True, 'met': faculty_count > 0},
            'subjects_with_faculty': {'count': subjects_with_faculty, 'required': False, 'met': True}
        }
        
        all_met = all(prereq['met'] for prereq in prerequisites.values() if prereq['required'])
        
        return JsonResponse({
            'prerequisites_met': all_met,
            'details': prerequisites
        })

    def generate_timetable_view(self, request):
        if request.method == 'POST':
            try:
                # Check prerequisites first
                rooms_count = Room.objects.count()
                timeslots_count = TimeSlot.objects.count()
                subjects_count = Subject.objects.count()
                faculty_count = User.objects.filter(role=User.Role.FACULTY).count()
                
                if not all([rooms_count, timeslots_count, subjects_count, faculty_count]):
                    missing = []
                    if not rooms_count: missing.append("Rooms")
                    if not timeslots_count: missing.append("Time Slots")
                    if not subjects_count: missing.append("Subjects")
                    if not faculty_count: missing.append("Faculty")
                    
                    self.message_user(
                        request, 
                        f"Cannot generate timetable. Missing: {', '.join(missing)}. Please add the required data first.", 
                        messages.ERROR
                    )
                    return HttpResponseRedirect("../")
                
                # Get current assignments count for comparison
                old_assignments_count = ClassAssignment.objects.count()
                
                # Generate timetable
                result = generate_timetable()
                
                if result:
                    new_assignments_count = ClassAssignment.objects.count()
                    self.message_user(
                        request, 
                        f"Timetable generated successfully! Created {new_assignments_count} class assignments (replaced {old_assignments_count} previous assignments).", 
                        messages.SUCCESS
                    )
                else:
                    self.message_user(
                        request, 
                        "Could not generate a valid timetable. This might be due to scheduling conflicts or insufficient resources. Please check your data and try again.", 
                        messages.ERROR
                    )
                    
            except Exception as e:
                self.message_user(
                    request, 
                    f"An error occurred while generating the timetable: {str(e)}", 
                    messages.ERROR
                )
            
            return HttpResponseRedirect("../")
        
        # GET request - show the generation form with prerequisites check
        context = dict(self.admin_site.each_context(request))
        
        # Add prerequisite information to context
        context.update({
            'rooms_count': Room.objects.count(),
            'timeslots_count': TimeSlot.objects.count(),
            'subjects_count': Subject.objects.count(),
            'faculty_count': User.objects.filter(role=User.Role.FACULTY).count(),
            'current_assignments_count': ClassAssignment.objects.count(),
        })
        
        return TemplateResponse(request, 'timetable/timetable_generator.html', context)'''

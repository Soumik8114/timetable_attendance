from django.contrib import admin
from .models import User, Feature, Teacher, Classroom, Course, Group, TimeSlot, Subject, TeacherEligibility

admin.site.register(User)
admin.site.register(Feature)
admin.site.register(Teacher)
admin.site.register(Classroom)
admin.site.register(Course)
admin.site.register(Group)
admin.site.register(TimeSlot)
admin.site.register(Subject)
admin.site.register(TeacherEligibility)

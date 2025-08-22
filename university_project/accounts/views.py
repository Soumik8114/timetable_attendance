from django.shortcuts import render,redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import NewUserForm # We will create this form next
from .models import User, Teacher, Classroom, Subject, TimeSlot, Group, Course, TeacherEligibility
import pygad
import numpy
# Import models from timetable/scheduler app
# from scheduler.models import Teacher, Classroom, Subject, TimeSlot

def register_view(request):
    """
    Handles user registration.
    """
    if request.method == "POST":
        form = NewUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            # After registration, redirect based on role
            if user.role == User.Role.STUDENT:
                return redirect('student_dashboard')
            elif user.role == User.Role.FACULTY:
                return redirect('faculty_dashboard')
            else:
                return redirect('admin_dashboard') # Or a generic welcome page
        else:
            # Show errors if form is invalid
            return render(request, "accounts/register.html", {"register_form": form})
    else:
        form = NewUserForm()
    return render(request, "accounts/register.html", {"register_form": form})


def login_view(request):
    """
    Handles user login and redirection.
    """
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                # CORE LOGIC: Redirect based on user role
                if user.role == User.Role.ADMIN:
                    return redirect('admin_dashboard')
                elif user.role == User.Role.STUDENT:
                    return redirect('student_dashboard')
                elif user.role == User.Role.FACULTY:
                    return redirect('faculty_dashboard')
        # Always render form with errors if not valid or not authenticated
        return render(request, "accounts/login.html", {"login_form": form})
    else:
        form = AuthenticationForm()
        
    return render(request, "accounts/login.html", {"login_form": form})


def logout_view(request):
    """
    Logs the user out and redirects to the login page.
    """
    logout(request)
    return redirect('login')


# --- Dashboard Views (Protected) ---

@login_required
def admin_dashboard(request):
    # Ensure only admins can access this page
    if request.user.role != User.Role.ADMIN:
        return redirect('login') # Or show an error page
    return render(request, 'accounts/admin_dashboard.html')

@login_required
def student_dashboard(request):
    # Ensure only students can access this page
    if request.user.role != User.Role.STUDENT:
        return redirect('login') # Or show an error page
    return render(request, 'accounts/student_dashboard.html')

@login_required
def faculty_dashboard(request):
    # Ensure only faculty can access this page
    if request.user.role != User.Role.FACULTY:
        return redirect('login') # Or show an error page
    return render(request, 'accounts/faculty_dashboard.html')

@login_required
def timetable_view(request):
    """
    Renders the timetable page for the logged-in user.
    """
    return render(request, "accounts/timetable.html")

@login_required
def attendance_records(request):
    return render(request,"accounts/faculty_attendance.html")

@login_required
def faculty_attendance_view(request):
    """
    Renders the faculty attendance page.
    """
    return render(request, "accounts/faculty_attendance.html")

@login_required
def generate_timetable(request):
    """
    Generates and displays the timetable.
    """
    # --- Entities from DB ---
    mock_teachers = {t.id: {"name": t.name} for t in Teacher.objects.all()}
    mock_rooms = {r.id: {"name": r.name, "capacity": r.capacity, "features": list(r.features.values_list('name', flat=True))} for r in Classroom.objects.all()}
    mock_courses = {c.id: {"name": c.name, "required_features": list(c.required_features.values_list('name', flat=True))} for c in Course.objects.all()}
    mock_groups = {g.id: {"name": g.name, "student_count": g.student_count} for g in Group.objects.all()}
    mock_teacher_eligibility = set((e.course.id, e.teacher.id) for e in TeacherEligibility.objects.all())
    events_to_schedule = [(i, e.course.id, e.group.id) for i, e in enumerate(Subject.objects.all())]
    timeslots = list(TimeSlot.objects.values_list('id', flat=True))

    def fitness_func(ga_instance, solution, solution_idx):
        num_events = len(events_to_schedule)
        assignments = solution.reshape(num_events, 3)
        hard_constraint_violations = 0
        soft_constraint_score = 0
        teacher_timeslots = {}
        room_timeslots = {}
        group_timeslots = {}
        for i, (teacher_id, room_id, timeslot_id) in enumerate(assignments):
            event_id, course_id, group_id = events_to_schedule[i]
            if (teacher_id, timeslot_id) in teacher_timeslots: hard_constraint_violations += 1
            else: teacher_timeslots[(teacher_id, timeslot_id)] = i
            if (room_id, timeslot_id) in room_timeslots: hard_constraint_violations += 1
            else: room_timeslots[(room_id, timeslot_id)] = i
            if (group_id, timeslot_id) in group_timeslots: hard_constraint_violations += 1
            else: group_timeslots[(group_id, timeslot_id)] = i
            if (course_id, teacher_id) not in mock_teacher_eligibility:
                hard_constraint_violations += 1
            if mock_groups[group_id]["student_count"] > mock_rooms[room_id]["capacity"]:
                hard_constraint_violations += 1
            required = mock_courses[course_id]["required_features"]
            available = mock_rooms[room_id]["features"]
            if not set(required).issubset(set(available)):
                hard_constraint_violations += 1
        for teacher_id, room_id, timeslot_id in assignments:
            soft_constraint_score += (len(timeslots) - timeslot_id)
        if hard_constraint_violations > 0:
            fitness = -1 * (hard_constraint_violations * 1000)
        else:
            fitness = soft_constraint_score
        return fitness

    gene_space = []
    for event in events_to_schedule:
        possible_teachers = [t_id for c_id, t_id in mock_teacher_eligibility if c_id == event[1]]
        possible_rooms = [r_id for r_id, room in mock_rooms.items()
                          if mock_groups[event[2]]["student_count"] <= room["capacity"] and
                          set(mock_courses[event[1]]["required_features"]).issubset(set(room["features"]))]
        gene_space.extend([possible_teachers, possible_rooms, timeslots])

    num_genes = len(events_to_schedule) * 3
    ga_instance = pygad.GA(
        num_generations=200,
        num_parents_mating=10,
        sol_per_pop=50,
        num_genes=num_genes,
        fitness_func=fitness_func,
        gene_space=gene_space,
        gene_type=int,
        parent_selection_type="sss",
        crossover_type="single_point",
        mutation_type="random",
        mutation_percent_genes=15,
        keep_parents=2)
    
    ga_instance.run()
    
    solution, solution_fitness, solution_idx = ga_instance.best_solution()
    
    best_solution_assignments = solution.reshape(len(events_to_schedule), 3)
    
    timetable = []
    for i, (teacher_id, room_id, timeslot_id) in enumerate(best_solution_assignments):
        event_id, course_id, group_id = events_to_schedule[i]
        timetable.append({
            "course": mock_courses[course_id]['name'],
            "group": mock_groups[group_id]['name'],
            "teacher": mock_teachers[teacher_id]['name'],
            "room": mock_rooms[room_id]['name'],
            "timeslot": TimeSlot.objects.get(id=timeslot_id)
        })

    return render(request, "accounts/timetable.html", {"timetable": timetable, "fitness": solution_fitness})

# @login_required
# def manage_timetable(request):
#     # Only allow admin/faculty to access this page
#     if request.user.role not in [User.Role.ADMIN, User.Role.FACULTY]:
#         return redirect('login')
#     teachers = Teacher.objects.all()
#     classrooms = Classroom.objects.all()
#     subjects = Subject.objects.all()
#     timeslots = TimeSlot.objects.all()
#     return render(request, 'scheduler/manage_timetable.html', {
#         'teachers': teachers,
#         'classrooms': classrooms,
#         'subjects': subjects,
#         'timeslots': timeslots,
#     })

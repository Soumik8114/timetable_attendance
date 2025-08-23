# in timetable/generator.py (or a new file like utils.py)
from .models import Teacher, Room, Course, StudentGroup

def generate_and_format_timetable(ga_instance, db_data, events_to_schedule):
    """
    Runs the genetic algorithm and returns the timetable output as a dictionary.
    """
    print("\nRunning Genetic Algorithm...")
    ga_instance.run()
    solution, solution_fitness, _ = ga_instance.best_solution()
    timetable_output = {"fitness_score": float(solution_fitness), "timetable": []}
    best_solution_assignments = solution.reshape(len(events_to_schedule), 3)
    for i, (teacher_id, room_id, timeslot_id) in enumerate(best_solution_assignments):
        event_id, course_id, group_id = events_to_schedule[i]
        event_details = {
            "event_id": event_id,
            "course": db_data['courses'][course_id]['name'],
            "group": db_data['groups'][group_id]['name'],
            "teacher": db_data['teachers'][teacher_id]['name'],
            "room": db_data['rooms'][room_id]['name'],
            "timeslot": int(timeslot_id)
        }
        timetable_output["timetable"].append(event_details)
    return timetable_output

def get_data_from_orm():
    """
    Queries the database using Django's ORM and structures the data
    for the genetic algorithm.
    """
    db_data = {
        'teachers': {t.id: {'name': t.name} for t in Teacher.objects.all()},
        'rooms': {r.id: {'name': r.name, 'capacity': r.capacity, 'features': r.features} for r in Room.objects.all()},
        'courses': {c.id: {'name': c.name, 'required_features': c.required_features} for c in Course.objects.all()},
        'groups': {g.id: {'name': g.name, 'student_count': g.student_count} for g in StudentGroup.objects.all()},
        'teacher_eligibility': set()
    }

    # Populate the teacher eligibility from the ManyToMany relationship
    for course in Course.objects.prefetch_related('teachers').all():
        for teacher in course.teachers.all():
            db_data['teacher_eligibility'].add((course.id, teacher.id))

    return db_data
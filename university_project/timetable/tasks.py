# in timetable/tasks.py
from celery import shared_task
import pygad
from .generator import get_data_from_orm, generate_and_format_timetable
from .fitness_func import fitness_func_builder
from .models import TimetableEvent, Course, Teacher, Room, StudentGroup # and others

@shared_task
def generate_timetable_task():
    """
    The Celery task that runs the entire GA process in the background.
    """
    # 1. Fetch data from the database within the task
    db_data = get_data_from_orm()

    # 2. Define the problem space (events, timeslots, etc.)
    # This logic would be part of your generator.py
    events_to_schedule = [] # Populate this list, e.g., [(event_id, course_id, group_id), ...]
    timeslots = [] # Populate this list
    
    # ... more setup for your gene_space, num_genes, etc. ...

    # 3. Build the fitness function with the fetched data
    fitness_function = fitness_func_builder(db_data, events_to_schedule, timeslots)

    # 4. Configure and run the GA instance
    ga_instance = pygad.GA(
        # ... your PyGAD parameters ...
        fitness_func=fitness_function
    )

    # This runs the GA and formats the result
    result = generate_and_format_timetable(ga_instance, db_data, events_to_schedule)
    
    # 5. Save the final timetable to the database
    if result["fitness_score"] > 0: # Check if a valid solution was found
        # First, clear any old timetable results for this run_id
        TimetableEvent.objects.filter(timetable_run_id="fall_2025_v1").delete()

        for event in result["timetable"]:
            # This requires some logic to map names back to model instances
            course_obj = Course.objects.get(name=event["course"])
            # ... get other objects ...
            
            TimetableEvent.objects.create(
                timetable_run_id="fall_2025_v1",
                course=course_obj,
                # ... save other fields ...
            )
    return result["fitness_score"]
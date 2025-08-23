def fitness_func_builder(db_data, events_to_schedule, timeslots):
    """
    A builder function that creates the fitness function with the necessary data enclosed.
    """
    def fitness_func(ga_instance, solution, solution_idx):
        num_events = len(events_to_schedule)
        assignments = solution.reshape(num_events, 3)
        hard_constraint_violations = 0
        teacher_timeslots, room_timeslots, group_timeslots = {}, {}, {}
        for i, (teacher_id, room_id, timeslot_id) in enumerate(assignments):
            _, course_id, group_id = events_to_schedule[i]
            if (teacher_id, timeslot_id) in teacher_timeslots: hard_constraint_violations += 1
            else: teacher_timeslots[(teacher_id, timeslot_id)] = i
            if (room_id, timeslot_id) in room_timeslots: hard_constraint_violations += 1
            else: room_timeslots[(room_id, timeslot_id)] = i
            if (group_id, timeslot_id) in group_timeslots: hard_constraint_violations += 1
            else: group_timeslots[(group_id, timeslot_id)] = i
            if (course_id, teacher_id) not in db_data['teacher_eligibility']: hard_constraint_violations += 1
            if db_data['groups'][group_id]["student_count"] > db_data['rooms'][room_id]["capacity"]: hard_constraint_violations += 1
            required = db_data['courses'][course_id]["required_features"]
            if required:
                available = db_data['rooms'][room_id]["features"] or []
                if not set(required).issubset(set(available)): hard_constraint_violations += 1
        soft_constraint_score = sum(len(timeslots) - timeslot_id for _, _, timeslot_id in assignments)
        return soft_constraint_score if hard_constraint_violations == 0 else -1 * (hard_constraint_violations * 1000)
    return fitness_func

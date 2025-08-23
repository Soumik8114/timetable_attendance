# csp_solver.py

# First, you need to install the library:
# pip install python-constraint

import constraint
import json

def solve_timetable():
    """
    Generates a timetable using a Constraint Satisfaction Problem solver
    with hardcoded demo data.
    """
    problem = constraint.Problem()

    # ---------------------------
    # 1. DEFINE YOUR DEMO DATA
    # ---------------------------
    faculties = ["Dr. Smith", "Prof. Jones", "Dr. Davis"]
    
    # Define which subjects each faculty can teach
    subjects = {
        "Dr. Smith": ["Math101", "Physics101"],
        "Prof. Jones": ["History202", "Math101"],
        "Dr. Davis": ["Chem301"]
    }

    rooms = ["Room-101", "Room-102"]
    days = ["Monday", "Tuesday", "Wednesday"]
    timeslots = ["09:00-10:30", "11:00-12:30", "14:00-15:30"]
    
    # ---------------------------
    # 2. DEFINE VARIABLES & DOMAIN (CSP setup)
    # ---------------------------
    # The variables are the classes that need to be scheduled.
    # A class is a unique combination of a faculty and a subject.
    classes_to_schedule = []
    for faculty, subjects_taught in subjects.items():
        for subject in subjects_taught:
            classes_to_schedule.append((faculty, subject))
            
    # The domain is the set of all possible assignments.
    # An assignment is a combination of a room, day, and timeslot.
    domain = []
    for room in rooms:
        for day in days:
            for timeslot in timeslots:
                domain.append((room, day, timeslot))

    # Add the variables and their domain to the problem solver.
    for a_class in classes_to_schedule:
        problem.addVariable(a_class, domain)

    # ---------------------------
    # 3. DEFINE CONSTRAINTS
    # ---------------------------
    # Constraint 1: A room can't be booked for two different classes at the same time.
    # The AllDifferentConstraint ensures that each class gets a unique (room, day, timeslot) tuple.
    problem.addConstraint(constraint.AllDifferentConstraint())

    # Constraint 2: A faculty member can't teach two classes at the same time.
    def faculty_time_conflict(assignment1, assignment2):
        # assignment1 and assignment2 are tuples like ('Room-101', 'Monday', '09:00-10:30')
        day1 = assignment1[1]
        time1 = assignment1[2]
        day2 = assignment2[1]
        time2 = assignment2[2]

        # If the day and time are the same, it's a conflict.
        if day1 == day2 and time1 == time2:
            return False
        return True

    # Apply the faculty constraint to every pair of classes taught by the same faculty.
    for i in range(len(classes_to_schedule)):
        for j in range(i + 1, len(classes_to_schedule)):
            class1 = classes_to_schedule[i]
            class2 = classes_to_schedule[j]
            
            # If the faculty is the same for both classes
            if class1[0] == class2[0]:
                problem.addConstraint(faculty_time_conflict, [class1, class2])

    # ---------------------------
    # 4. SOLVE THE PROBLEM
    # ---------------------------
    print("⏳ Attempting to find a valid timetable solution...")
    # getSolutions() finds all possible valid timetables. We'll just use the first one.
    solutions = problem.getSolutions()

    if not solutions:
        return "❌ No solution found! The problem is over-constrained (e.g., not enough rooms/time)."
    
    # ---------------------------
    # 5. FORMAT THE OUTPUT
    # ---------------------------
    first_solution = solutions[0]
    
    # Organize the flat solution into a dictionary grouped by faculty.
    timetable = {faculty: [] for faculty in faculties}
    for (faculty, subject), (room, day, timeslot) in first_solution.items():
        timetable[faculty].append({
            "subject": subject,
            "room": room,
            "day": day,
            "timeslot": timeslot
        })
        
    return timetable

# --- Run the solver and print the result ---
if __name__ == '__main__':
    solution = solve_timetable()
    
    if isinstance(solution, str):
        print(solution)
    else:
        print("\n✅ Timetable Generated Successfully!\n")
        # Pretty-print the dictionary using the json library
        print(json.dumps(solution, indent=4))
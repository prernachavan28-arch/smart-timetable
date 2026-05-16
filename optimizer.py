import random

def generate_optimized_timetable(subjects, teachers, classrooms, timeslots):

    timetable = []

    if not subjects or not teachers or not classrooms or not timeslots:
        return []

    # Maximum 6 lectures per day
    max_lectures_per_day = 6

    # Track used slots
    used_slots = set()

    # Count lectures per day
    day_count = {
        "Monday": 0,
        "Tuesday": 0,
        "Wednesday": 0,
        "Thursday": 0,
        "Friday": 0,
        "Saturday": 0
    }

    # Shuffle timeslots for better distribution
    random.shuffle(timeslots)

    for subject in subjects:

        subject_name = subject["name"]
        year = subject["year"]
        subject_type = subject["subject_type"]
        lectures_per_week = subject["lectures_per_week"]

        # Select teacher
        teacher = random.choice(teachers)

        # Select classroom based on type
        if subject_type.lower() == "lab":
            valid_rooms = [
                room for room in classrooms
                if "lab" in room["room_no"].lower()
            ]
        else:
            valid_rooms = [
                room for room in classrooms
                if "lab" not in room["room_no"].lower()
            ]

        if not valid_rooms:
            continue

        classroom = random.choice(valid_rooms)

        assigned = 0

        for slot in timeslots:

            if assigned >= lectures_per_week:
                break

            slot_id = slot["id"]
            day = slot["day"]

            # Limit 6 lectures per day
            if day_count[day] >= max_lectures_per_day:
                continue

            unique_key = (year, slot_id)

            # Avoid duplicate slot usage
            if unique_key in used_slots:
                continue

            timetable.append({
                "year": year,
                "subject": subject_name,
                "teacher": teacher["name"],
                "classroom": classroom["room_no"],
                "timeslot": f"{day} {slot['slot']}",
                "subject_type": subject_type
            })

            used_slots.add(unique_key)

            day_count[day] += 1

            assigned += 1

    return timetable
from pymongo import MongoClient
from datetime import datetime
import uuid

client = MongoClient("mongodb://localhost:27017")
db = client["university_db"]


def uid():
    return str(uuid.uuid4())[:6].upper()


def letter(score):
    for t, l in [
        (95, "A+"),
        (90, "A"),
        (85, "B+"),
        (80, "B"),
        (75, "C+"),
        (70, "C"),
        (60, "D")
    ]:
        if score >= t: return l
    return "F"


def print_student(s):
    pi = s.get("personal_info", {})
    ai = s.get("academic_info", {})
    print()
    print(f"ID: {s.get('student_id')}")
    print(f"Name: {pi.get('last_name')} {pi.get('first_name')}")
    print(f"Email: {pi.get('email')}")
    print(f"Faculty: {ai.get('faculty')}")
    print(f"Group: {ai.get('group')}")
    print(f"GPA: {ai.get('gpa')}")
    print(f"Status: {ai.get('status')}")


def add_student():
    print()
    print("Add student")
    first = input("Name: ")
    last = input("Surname: ")
    email = input("Email: ")
    faculty = input("Faculty: ")
    group = input("Group: ")
    year = int(input("Course: "))
    sid = f"STU-{datetime.now().year}-{uid()}"
    db.students.insert_one({
        "student_id": sid,
        "personal_info": {
            "first_name": first,
            "last_name": last,
            "email": email
        },
        "academic_info": {
            "faculty": faculty,
            "group": group,
            "year": year,
            "status": "active",
            "gpa": 0.0
        },
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    })
    print(f"Added: {sid}")


def find_student():
    print()
    print("Find student")
    s = db.students.find_one({"student_id": input("ID: ")}, {"_id": 0})
    if s:
        print_student(s)
    else:
        print("ERROR: STUDENT NOT FOUND!")


def search_student():
    print()
    print("Find student by name/surname")
    q = input("Name/Surname: ")
    results = list(db.students.find(
        {"$or": [
            {"personal_info.first_name": {"$regex": q, "$options": "i"}},
            {"personal_info.last_name": {"$regex": q, "$options": "i"}},
        ]},
        {"_id": 0}
    ).limit(1000))
    print(f"Found students: {len(results)}")
    for s in results:
        print_student(s)


def update_gpa():
    print()
    print("Update GOA")
    sid = input("ID: ")
    gpa = float(input("New GPA value: "))
    db.students.update_one(
        {"student_id": sid},
        {"$set": {"academic_info.gpa": gpa, "updated_at": datetime.now()}}
    )
    print("DONE")


def update_status():
    print()
    print("Update status")
    sid = input("ID: ")
    status = input("New status: ")
    db.students.update_one(
        {"student_id": sid},
        {"$set": {"academic_info.status": status, "updated_at": datetime.now()}}
    )
    print("DONE")


def delete_student():
    print()
    print("Delete student")
    sid = input("ID: ")
    db.students.delete_one({"student_id": sid})
    print("DONE")


def show_grades():
    print()
    print("Show grades")
    sid = input("ID: ")
    grades = list(db.grades.find({"student_id": sid}, {"_id": 0}))
    if not grades:
        print("No marks")
        return
    for g in grades:
        mark = "passed" if g.get("passed") else "not passed"
        print(f"{mark} {g.get('course_id')} {g.get('semester')} {g.get('final_grade'):.1f} {g.get('letter_grade')}")


def course_stats():
    print()
    print("Course stats")
    cid = input("ID: ")
    semester = input("Semester: ")
    r = list(db.grades.aggregate([
        {"$match": {"course_id": cid, "semester": semester}},
        {"$group": {
            "_id": None,
            "avg": {"$avg": "$final_grade"},
            "total": {"$sum": 1},
            "passed": {"$sum": {"$cond": ["$passed", 1, 0]}},
        }}
    ]))
    if not r:
        print("Course not found")
        return
    row = r[0]
    print(f"Students: {row['total']}")
    print(f"Passed: {row['passed']}")
    print(f"GPA: {row['avg']:.1f}")


def show_stats():
    print()
    for row in db.students.aggregate([
        {"$group": {"_id": "$academic_info.faculty", "n": {"$sum": 1}, "gpa": {"$avg": "$academic_info.gpa"}}},
        {"$sort": {"n": -1}},
    ]):
        print(f"Faculty name: {row['_id'] or '?'}; count of students: {row['n']}; average GPA: {row['gpa']:.2f}")
    print()
    print(f"Total marks: {db.grades.count_documents({})}")
    print(f"Total students: {db.students.count_documents({})}")


MENU = {
    1: ("Add student", add_student),
    2: ("Find student by ID", find_student),
    3: ("Find student by name or surname", search_student),
    4: ("Update GPA", update_gpa),
    5: ("Update status", update_status),
    6: ("Delete student", delete_student),
    7: ("Get student's grades", show_grades),
    8: ("Get course stats", course_stats),
    9: ("Get common stats", show_stats),
    0: ("Exit", None),
}


def main():
    print("CLI for Homework by NO-SQL DB by Melnikov Igor")
    while True:
        print()
        for i, (label, _) in MENU.items():
            print(f" {i:>2}. {label}")
        choice = input("Enter command ID: ").strip()
        if choice == "0":
            break
        if choice.isnumeric() and int(choice) in MENU:
            MENU[int(choice)][1]()
        else:
            print("Wrong command!!!")


if __name__ == "__main__":
    main()

from concurrent.futures import ThreadPoolExecutor, as_completed
import datetime
import json
import os
from pymongo import MongoClient
import random
import statistics
import time
import uuid

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "university_db"
THREADS = 20
OPS = 50000


def get_db():
    return MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)[DB_NAME]


def measure(fn):
    t = time.perf_counter()
    fn()
    return (time.perf_counter() - t) * 1000


def run_parallel(tasks):
    times = []
    errors = 0
    with ThreadPoolExecutor(max_workers=THREADS) as ex:
        futures = [ex.submit(t) for t in tasks]
        for f in as_completed(futures):
            try:
                times.append(f.result())
            except Exception:
                errors += 1
    return times, errors


def print_result(name, times, errors):
    if not os.path.exists('times'):
        os.makedirs('times')
    with open(f'times/{name}.json', 'w') as file:
        json.dump(
            {
                "times": times,
                "errors": errors
            },
            file,
            indent=4
        )
    print(f"  {name:<18} avg={statistics.mean(times):>6.1f}ms  p95={sorted(times)[int(len(times)*0.95)]:>6.1f}ms  p99={sorted(times)[int(len(times)*0.99)]:>6.1f}ms  err={errors}")


def rand_email():
    return f"test.{str(uuid.uuid4())[:6]}@test.ru"


def rand_sid():
    return f"STU-TEST-{str(uuid.uuid4())[:6].upper()}"


def main():
    db = get_db()
    student_ids = [d["student_id"] for d in db.students.find({}, {"student_id": 1,"_id": 0})]
    course_ids = [d["course_id"] for d in db.courses.find({}, {"course_id": 1, "_id": 0})]
    faculties = [d["_id"] for d in db.students.aggregate([{"$group": {"_id": "$academic_info.faculty"}}])]

    print("READING OPERATIONS")
    db = get_db()
    read_by_id = [lambda: measure(lambda: db.students.find_one({"student_id": random.choice(student_ids)})) for _ in range(OPS)]
    read_faculty = [lambda: measure(lambda: list(db.students.find({"academic_info.faculty": random.choice(faculties)}).limit(20))) for _ in range(OPS)]
    read_grades = [lambda: measure(lambda: list(db.grades.find({"student_id": random.choice(student_ids)}, {"_id": 0}).limit(10))) for _ in range(OPS)]
    read_courses = [lambda: measure(lambda: list(db.courses.find({}, {"_id": 0}))) for _ in range(OPS)]
    t, e = run_parallel(read_by_id)
    print_result("reading_student_id", t, e)
    t, e = run_parallel(read_faculty)
    print_result("reading_by_faculty", t, e)
    t, e = run_parallel(read_grades)
    print_result("reading_grades", t, e)
    t, e = run_parallel(read_courses)
    print_result("reading_courses", t, e)

    print("MODIFICATION OPERATIONS")
    db = get_db()
    inserts = [lambda: measure(lambda: db.students.insert_one({
        "student_id": rand_sid(),
        "personal_info": {
            "first_name": "Иван",
            "last_name": "Иванов",
            "email": rand_email()
        },
        "academic_info": {
            "faculty": "ФКН",
            "group": "FCS-24-1",
            "year": 1,
            "status": "active",
            "gpa": 5.0
        },
        "created_at": datetime.datetime.now(),
    })) for _ in range(OPS)]
    updates = [lambda: measure(lambda: db.students.update_one(
        {"student_id": random.choice(student_ids)},
        {"$set": {"academic_info.gpa": random.random() * 3.0 + 2.0}}
    )) for _ in range(OPS)]

    def do_delete():
        s = db.students.find_one({"student_id": {"$regex": "^STU-TEST-"}}, {"student_id":1})
        if s: db.students.delete_one({"student_id": s["student_id"]})

    deletes = [lambda: measure(do_delete) for _ in range(OPS // 2)]
    t, e = run_parallel(inserts)
    print_result("insert_student", t, e)
    t, e = run_parallel(updates)
    print_result("update_gpa", t, e)
    t, e = run_parallel(deletes)
    print_result("delete_student", t, e)

    print("AGGREGATION OPERATIONS")
    db = get_db()
    agg_faculty = [lambda: measure(lambda: list(db.students.aggregate([
        {"$group": {"_id": "$academic_info.faculty", "avg_gpa": {"$avg": "$academic_info.gpa"}, "count": {"$sum": 1}}},
        {"$sort": {"avg_gpa": -1}},
    ]))) for _ in range(OPS)]
    agg_grades = [lambda: measure(lambda: list(db.grades.aggregate([
        {"$match": {"course_id": random.choice(course_ids)}},
        {"$group": {"_id": "$letter_grade", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]))) for _ in range(OPS)]
    agg_top = [lambda: measure(lambda: list(db.students.aggregate([
        {"$match": {"academic_info.status": "active"}},
        {"$sort": {"academic_info.gpa": -1}},
        {"$limit": 10},
        {"$project": {"student_id": 1, "academic_info.gpa": 1, "_id": 0}},
    ]))) for _ in range(OPS)]
    agg_passed = [lambda: measure(lambda: list(db.grades.aggregate([
        {"$group": {"_id": "$passed", "count": {"$sum": 1}, "avg": {"$avg": "$final_grade"}}},
    ]))) for _ in range(OPS)]
    t, e = run_parallel(agg_faculty)
    print_result("gpa_by_faculties", t, e)
    t, e = run_parallel(agg_grades)
    print_result("grades_by_cources", t, e)
    t, e = run_parallel(agg_top)
    print_result("top_students", t, e)
    t, e = run_parallel(agg_passed)
    print_result("aggregated_passed", t, e)


if __name__ == '__main__':
    main()

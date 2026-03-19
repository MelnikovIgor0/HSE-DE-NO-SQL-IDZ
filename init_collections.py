from datetime import datetime, date, timedelta
import random
import sys
import uuid

from pymongo import MongoClient, ASCENDING, DESCENDING, IndexModel
from pymongo.errors import BulkWriteError

FACULTIES = {
    "Информационные технологии": {
        "code": "IT",
        "departments": [
            "Программная инженерия",
            "Информационные системы",
            "Кибербезопасность",
            "Искусственный интеллект"
        ]
    },
    "Математика и механика": {
        "code": "MAT",
        "departments": [
            "Прикладная математика",
            "Математический анализ",
            "Теория вероятностей"
        ]
    },
    "Физический факультет": {
        "code": "PHY",
        "departments": [
            "Теоретическая физика",
            "Экспериментальная физика",
            "Квантовая физика"
        ]
    },
    "Экономический факультет": {
        "code": "ECO",
        "departments": [
            "Финансы и кредит",
            "Менеджмент",
            "Маркетинг",
            "Бухгалтерский учёт"
        ]
    },
    "Юридический факультет": {
        "code": "UR",
        "departments": [
            "Гражданское право",
            "Уголовное право",
            "Международное право"
        ]
    }
}

COURSES = [
    {
        "course_id": "CS-101",
        "title": "Введение в программирование",
        "faculty": "Информационные технологии",
        "credits": 4,
        "year": 1,
        "semester_num": 1
    },
    {
        "course_id": "CS-102",
        "title": "Основы алгоритмов",
        "faculty": "Информационные технологии",
        "credits": 3,
        "year": 1,
        "semester_num": 2
    },
    {
        "course_id": "CS-201",
        "title": "Структуры данных",
        "faculty": "Информационные технологии",
        "credits": 4,
        "year": 2,
        "semester_num": 3
    },
    {
        "course_id": "CS-202",
        "title": "Операционные системы",
        "faculty": "Информационные технологии",
        "credits": 4,
        "year": 2,
        "semester_num": 4
    },
    {
        "course_id": "CS-301",
        "title": "Базы данных",
        "faculty": "Информационные технологии",
        "credits": 4,
        "year": 3,
        "semester_num": 5
    },
    {
        "course_id": "CS-302",
        "title": "Компьютерные сети",
        "faculty": "Информационные технологии",
        "credits": 3,
        "year": 3,
        "semester_num": 6
    },
    {
        "course_id": "CS-401",
        "title": "Машинное обучение",
        "faculty": "Информационные технологии",
        "credits": 5,
        "year": 4,
        "semester_num": 7
    },
    {
        "course_id": "CS-402",
        "title": "Распределённые системы",
        "faculty": "Информационные технологии",
        "credits": 4,
        "year": 4,
        "semester_num": 8
    },
    {
        "course_id": "MATH-101",
        "title": "Математический анализ I",
        "faculty": "Математика и механика",
        "credits": 5,
        "year": 1,
        "semester_num": 1
    },
    {
        "course_id": "MATH-102",
        "title": "Математический анализ II",
        "faculty": "Математика и механика",
        "credits": 5,
        "year": 1,
        "semester_num": 2
    },
    {
        "course_id": "MATH-201",
        "title": "Линейная алгебра",
        "faculty": "Математика и механика",
        "credits": 4,
        "year": 2,
        "semester_num": 3
    },
    {
        "course_id": "MATH-301",
        "title": "Теория вероятностей",
        "faculty": "Математика и механика",
        "credits": 4,
        "year": 3,
        "semester_num": 5
    },
    {
        "course_id": "PHY-101",
        "title": "Механика",
        "faculty": "Физический факультет",
        "credits": 5,
        "year": 1,
        "semester_num": 1
    },
    {
        "course_id": "PHY-201",
        "title": "Электродинамика",
        "faculty": "Физический факультет",
        "credits": 5,
        "year": 2,
        "semester_num": 3
    },
    {
        "course_id": "PHY-301",
        "title": "Квантовая механика",
        "faculty": "Физический факультет",
        "credits": 5,
        "year": 3,
        "semester_num": 5
    },
    {
        "course_id": "ECO-101",
        "title": "Микроэкономика",
        "faculty": "Экономический факультет",
        "credits": 4,
        "year": 1,
        "semester_num": 1
    },
    {
        "course_id": "ECO-201",
        "title": "Макроэкономика",
        "faculty": "Экономический факультет",
        "credits": 4,
        "year": 2,
        "semester_num": 3
    },
    {
        "course_id": "ECO-301",
        "title": "Финансовый менеджмент",
        "faculty": "Экономический факультет",
        "credits": 4,
        "year": 3,
        "semester_num": 5
    },
    {
        "course_id": "GEN-101",
        "title": "Английский язык I",
        "faculty": None,
        "credits": 3,
        "year": 1,
        "semester_num": 1
    },
    {
        "course_id": "GEN-102",
        "title": "Английский язык II",
        "faculty": None,
        "credits": 3,
        "year": 1,
        "semester_num": 2
    },
    {
        "course_id": "GEN-201",
        "title": "Философия",
        "faculty": None,
        "credits": 3,
        "year": 2,
        "semester_num": 3
    },
    {
        "course_id": "GEN-202",
        "title": "История",
        "faculty": None,
        "credits": 3,
        "year": 2,
        "semester_num": 4
    },
    {
        "course_id": "GEN-301",
        "title": "Физическая культура",
        "faculty": None,
        "credits": 2,
        "year": 1,
        "semester_num": 1
    }
]

TEACHERS = [
    {
        "name": "Иванов Иван Иванович",
        "email": "iiivanov@university.ru",
        "title": "Профессор"
    },
    {
        "name": "Петрова Мария Сергеевна",
        "email": "mspetrova@university.ru",
        "title": "Доцент"
    },
    {
        "name": "Сидоров Сидор Сидорович",
        "email": "sssidorov@university.ru",
        "title": "Доцент"
    },
    {
        "name": "Козлова Анна Владимировна",
        "email": "avkozlova@university.ru",
        "title": "Старший преподаватель"
    },
    {
        "name": "Новиков Игорь Романович",
        "email": "irnovikov@university.ru",
        "title": "Профессор"
    },
    {
        "name": "Морозова Елена Юрьевна",
        "email": "eymorozova@university.ru",
        "title": "Доцент"
    },
    {
        "name": "Волков Сергей Андреевич",
        "email": "savolkov@university.ru",
        "title": "Ассистент"
    },
    {
        "name": "Орлова Татьяна Ивановна",
        "email": "tiorlova@university.ru",
        "title": "Профессор"
    }
]

ROOMS = [
    "A-101",
    "A-102",
    "A-201",
    "A-202",
    "A-301",
    "B-105",
    "B-205",
    "C-110",
    "C-210",
    "D-101",
    "D-102",
    "D-103"
]

DAYS = [
    "Понедельник",
    "Вторник",
    "Среда",
    "Четверг",
    "Пятница",
    "Суббота"
]

TIMES = [
    "09:30",
    "11:10",
    "13:00",
    "14:40",
    "16:20",
    "18:10",
    "19:40"
]

SEMESTERS = [
    "2020-fall",
    "2021-spring",
    "2021-fall",
    "2022-spring",
    "2022-fall",
    "2023-spring",
    "2023-fall",
    "2024-spring",
    "2024-fall"
]

FIRST_NAMES = {
    "M": [
        "Александр",
        "Иван",
        "Дмитрий",
        "Сергей",
        "Андрей",
        "Михаил",
        "Алексей",
        "Николай",
        "Антон",
        "Артём"
    ],
    "F": [
        "Анна",
        "Мария",
        "Елена",
        "Ольга",
        "Наталья",
        "Татьяна",
        "Екатерина",
        "Юлия",
        "Дарья",
        "Полина"
    ]
}
LAST_NAMES = {
    "M": [
        "Иванов",
        "Петров",
        "Сидоров",
        "Козлов",
        "Новиков",
        "Морозов",
        "Волков",
        "Орлов",
        "Соколов",
        "Смирнов"
    ],
    "F": [
        "Иванова",
        "Петрова",
        "Сидорова",
        "Козлова",
        "Новикова",
        "Морозова",
        "Волкова",
        "Орлова",
        "Соколова",
        "Смирнова"
    ],
}

CITIES = [
    "Москва",
    "Санкт-Петербург",
    "Новосибирск",
    "Екатеринбург",
    "Казань",
    "Нижний Новгород",
    "Челябинск",
    "Самара"
]


def letter_grade(score):
    for threshold, letter in [
        (95, "A+"),
        (90, "A"),
        (85, "B+"),
        (80, "B"),
        (75, "C+"),
        (70, "C"),
        (65, "D+"),
        (60, "D")
    ]:
        if score >= threshold:
            return letter
    return "F"


def final_score(midterm, final, assignments, attendance):
    return (midterm + final + sum(assignments) / len(assignments) + attendance) / 4


def gen_student(enroll_y):
    g = random.choice(["M", "F"])
    faculty_name = random.choice(list(FACULTIES.keys()))
    fac = FACULTIES[faculty_name]
    uid = str(uuid.uuid4())[:6].upper()
    dob = date.today() - timedelta(days=random.randint(18 * 365, 26 * 365))
    study_yr = max(1, min(datetime.now().year - enroll_y + 1, 6))
    return {
        "student_id": f"STU-{enroll_y}-{uid}",
        "personal_info": {
            "first_name": random.choice(FIRST_NAMES[g]),
            "last_name": random.choice(LAST_NAMES[g]),
            "date_of_birth": datetime.combine(dob, datetime.min.time()),
            "gender": g,
            "email": f"{uid.lower()}.{enroll_y}@student.university.ru",
            "phone": f"+7-9{random.randint(10, 99)}-{random.randint(100, 999)}-{random.randint(10, 99)}-{random.randint(10, 99)}",
        },
        "academic_info": {
            "faculty": faculty_name,
            "department": random.choice(fac["departments"]),
            "group": f"{fac['code']}-{str(enroll_y)[-2:]}-{random.randint(1, 4)}",
            "year": study_yr,
            "enrollment_date": datetime(enroll_y, 9, 1),
            "status": random.choice(["active"] * 8 + ["academic_leave", "expelled"]),
            "gpa": 2 + random.random() * 3,
        },
        "address": {
            "city": random.choice(CITIES),
            "dormitory": random.choice([True, False])
        },
        "created_at": datetime.now(),
    }


def gen_course(raw):
    slots = []
    used = set()
    for _ in range(random.randint(1, 3)):
        for _ in range(20):
            day, time = random.choice(DAYS), random.choice(TIMES)
            if (day, time) not in used:
                used.add((day, time))
                slots.append({
                    "day": day,
                    "time": time,
                    "room": random.choice(ROOMS),
                    "type": random.choice(["lecture", "seminar", "lab"])
                })
                break
    return {
        **raw,
        "teacher": random.choice(TEACHERS),
        "schedule": slots,
        "max_students": random.randint(20, 40),
        "created_at": datetime.now()
    }


def gen_enrollment(student_id, course_id, semester):
    return {
        "enrollment_id": f"ENR-{str(uuid.uuid4())[:8].upper()}",
        "student_id": student_id,
        "course_id": course_id,
        "semester": semester,
        "status": random.choice(["active"] * 7 + ["completed", "dropped"]),
        "enrolled_at": datetime.now(),
    }


def gen_grade(student_id, course_id, semester):
    midterm = random.random() * 0.65 + 0.35
    final = random.random() * 0.65 + 0.35
    assignments = [random.random() * 0.65 + 0.35 for _ in range(random.randint(3, 6))]
    attendance = round(random.random() * 0.9 + 0.1, 1)
    fg = final_score(midterm, final, assignments, attendance)
    return {
        "grade_id": f"GRD-{str(uuid.uuid4())[:8].upper()}",
        "student_id": student_id,
        "course_id": course_id,
        "semester": semester,
        "scores": {
            "midterm": midterm,
            "final": final,
            "assignments": assignments,
            "attendance": attendance
        },
        "final_grade": fg,
        "letter_grade": letter_grade(fg),
        "passed": fg >= 3.5,
        "created_at": datetime.now(),
    }


VALIDATORS = {
    "students": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["student_id", "personal_info", "academic_info"],
        "properties": {
            "student_id": {"bsonType": "string"},
            "personal_info": {"bsonType": "object", "required": ["first_name", "last_name", "email"]},
            "academic_info": {"bsonType": "object", "required": ["faculty", "group", "year"]},
        },
    }},
    "courses": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["course_id", "title", "credits"],
        "properties": {
            "course_id": {"bsonType": "string"},
            "title": {"bsonType": "string"},
            "credits": {"bsonType": "int", "minimum": 1, "maximum": 10},
        },
    }},
    "grades": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["grade_id", "student_id", "course_id", "final_grade"],
        "properties": {
            "final_grade": {"bsonType": "double", "minimum": 0, "maximum": 100},
            "passed": {"bsonType": "bool"},
        },
    }},
    "enrollments": {"$jsonSchema": {
        "bsonType": "object",
        "required": ["enrollment_id", "student_id", "course_id", "semester"],
    }},
}

INDEXES = {
    "students": [
        IndexModel([("student_id", ASCENDING)], unique=True, name="idx_student_id"),
        IndexModel([("personal_info.email", ASCENDING)], name="idx_email"),
        IndexModel([("academic_info.faculty", ASCENDING), ("academic_info.group", ASCENDING)], name="idx_faculty_group")
    ],
    "courses": [
        IndexModel([("course_id", ASCENDING)], unique=True, name="idx_course_id"),
        IndexModel([("faculty", ASCENDING)], name="idx_faculty")
    ],
    "grades": [
        IndexModel([("grade_id", ASCENDING)], unique=True, name="idx_grade_id"),
        IndexModel([("student_id", ASCENDING), ("semester", ASCENDING)], name="idx_student_semester"),
        IndexModel([("final_grade", DESCENDING)], name="idx_final_grade")
    ],
    "enrollments": [
        IndexModel([("enrollment_id", ASCENDING)], unique=True, name="idx_enrollment_id"),
        IndexModel([("student_id", ASCENDING), ("course_id", ASCENDING), ("semester", ASCENDING)], name="idx_student_course_sem")
    ],
}


def bulk_insert(collection, documents):
    ok = 0
    for start in range(0, len(documents), 500):
        batch = documents[start:start + 500]
        try:
            ok += len(collection.insert_many(batch, ordered=False).inserted_ids)
        except BulkWriteError as e:
            ok += e.details.get("nInserted", 0)
    return ok


def setup_db(db):
    for name, validator in VALIDATORS.items():
        if name not in db.list_collection_names():
            db.create_collection(name, validator=validator, validationLevel="moderate", validationAction="warn")
        else:
            db.command({"collMod": name, "validator": validator, "validationLevel": "moderate", "validationAction": "warn"})
    for name, indexes in INDEXES.items():
        db[name].create_indexes(indexes)


def main():
    num_students = 1000
    courses_per_student = 6
    try:
        client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        sys.exit(1)
    db = client["university_db"]
    setup_db(db)
    if db["courses"].count_documents({}) < len(COURSES):
        bulk_insert(db["courses"], [gen_course(c) for c in COURSES])
    year_now = datetime.now().year
    seen_emails = set()
    students = []
    for _ in range(num_students):
        enroll_y = year_now - random.choices(range(1, 7))[0] + 1
        doc = gen_student(enroll_y)
        while doc["personal_info"]["email"] in seen_emails:
            uid = str(uuid.uuid4())[:6].upper()
            doc["personal_info"]["email"] = f"{uid.lower()}.{enroll_y}@student.university.ru"
            doc["student_id"] = f"STU-{enroll_y}-{uid}"
        seen_emails.add(doc["personal_info"]["email"])
        students.append(doc)
    bulk_insert(db["students"], students)
    student_ids = [d["student_id"] for d in db["students"].find({}, {"student_id": 1, "_id": 0})]
    course_ids = [c["course_id"] for c in COURSES]
    enrollments = []
    grades = []
    seen = set()
    for sid in student_ids:
        for cid in random.sample(course_ids, min(courses_per_student, len(course_ids))):
            sem = random.choice(SEMESTERS)
            if (sid, cid, sem) in seen:
                continue
            seen.add((sid, cid, sem))
            enrollments.append(gen_enrollment(sid, cid, sem))
            grades.append(gen_grade(sid, cid, sem))
    bulk_insert(db["enrollments"], enrollments)
    bulk_insert(db["grades"], grades)
    client.close()
    print("SUCCESS")


if __name__ == "__main__":
    main()

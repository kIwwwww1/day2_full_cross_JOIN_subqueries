import sqlite3

# Таблицы:

# students (id, name, email, reg_date)
# courses (id, title, category)
# enrollments (id, student_id, course_id, enroll_date)
# payments (id, enrollment_id, amount, status, paid_at)

# Твои задачи:

# 1 Получить список всех студентов и курсов, на которые они записаны (включая тех, кто никуда не записан).
# 2 Найти все курсы, на которые никто не записался.
# 3 Вывести топ-3 студентов по общей сумме оплат
# 4 Найти студентов, которые записались хотя бы на один курс, но не оплатили ни одного.
# 5 Вывести список категорий курсов и количество студентов в каждой категории.
# 6 Найти среднюю сумму оплат на курс.
# 7 Показать последние 5 оплат с именем студента и названием курса.
# 8 Вывести студентов, которые записаны более чем на 2 курса.

students = [
    ("Иван Иванов", "ivan@example.com"),         # 2 курса
    ("Мария Петрова", "maria@example.com"),     # 2 курса
    ("Алексей Смирнов", "alexey@example.com"),  # 1 курс
    ("Ольга Кузнецова", "olga@example.com"),    # 1 курс
    ("Дмитрий Соколов", "dmitry@example.com"),  # 0 курсов
    ("Сергей Волков", "sergey@example.com"),    # 1 курс
    ("Анна Морозова", "anna@example.com"),      # 1 курс
    ("Павел Федоров", "pavel@example.com"),     # 0 курсов
]

courses = [
    ("Python Backend", "Backend"),
    ("Java Backend", "Backend"),
    ("React Frontend", "Frontend"),
    ("Vue Frontend", "Frontend"),
    ("Data Science", "Data"),
    ("Machine Learning", "Data"),
    ("DevOps", "Fundamentals"),
]

enrollments = [
    (1, 1),  # Иван -> Python Backend
    (1, 3),  # Иван -> React Frontend   (Иван = 2 курса)

    (2, 2),  # Мария -> Java Backend
    (2, 5),  # Мария -> Data Science    (Мария = 2 курса)

    (3, 4),  # Алексей -> Vue Frontend
    (4, 6),  # Ольга -> Machine Learning
    (6, 1),  # Сергей -> Python Backend
    (7, 3),  # Анна -> React Frontend
    # Дмитрий (5) и Павел (8) без курсов
]

payments = [
    (1, 100.0, "paid"),     # Иван оплатил Backend
    (2, 120.0, "failed"),   # Иван не смог оплатить Frontend

    (3, 150.0, "paid"),     # Мария оплатила Java
    (4, 0.0, "pending"),    # Мария еще не оплатила Data Science

    (5, 130.0, "paid"),     # Алексей оплатил Vue
    (6, 200.0, "paid"),     # Ольга оплатила ML

    (7, 90.0, "paid"),      # Сергей оплатил Python
    (8, 110.0, "failed"),   # Анна не смогла оплатить React
]

def drop_table():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""DROP TABLE IF EXISTS students""")
        c.execute("""DROP TABLE IF EXISTS courses""")
        c.execute("""DROP TABLE IF EXISTS enrollments""")
        c.execute("""DROP TABLE IF EXISTS payments""")
        conn.commit()

def create_table():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            reg_date DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT
        );
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enroll_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE
        );
        """)

        c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            enrollment_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            status TEXT CHECK(status IN ('pending','paid','failed')) DEFAULT 'pending',
            paid_at DATETIME,
            FOREIGN KEY (enrollment_id) REFERENCES enrollments(id) ON DELETE CASCADE
        );
        """)
        conn.commit()
            
def add_data():

    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.executemany("INSERT INTO students (name, email) VALUES (?, ?);", students)
        c.executemany("INSERT INTO courses (title, category) VALUES (?, ?);", courses)
        c.executemany("INSERT INTO enrollments (student_id, course_id) VALUES (?, ?);", enrollments)
        c.executemany("INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?);", payments)
        conn.commit()

drop_table()
create_table()
add_data()

# 1 (Получить список всех студентов и курсов, на которые они записаны (включая тех, кто никуда не записан))
def all_students():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""SELECT s.name, c.title FROM students s LEFT JOIN enrollments e ON s.id = e.student_id LEFT JOIN courses c ON e.course_id = c.id""")
        for i in c.fetchall():
            print(f'Name | {i[0]} | Course {i[-1]}')

# 2 Найти все курсы, на которые никто не записался
def no_students():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""SELECT c.title FROM enrollments e RIGHT JOIN courses c ON e.course_id  = c.id WHERE e.course_id IS NULL""")
        for i in c.fetchall():
            print(f'Course | {i[0]}')

# 3 Вывести топ-3 студентов по общей сумме оплат (status = paid)
def top3_total_price():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""SELECT s.id, s.name, SUM(p.amount) AS total_price FROM enrollments e JOIN students s ON s.id = e.student_id 
                  JOIN payments p ON e.id = p.enrollment_id  AND p.status = 'paid'
                  GROUP BY s.name ORDER BY total_price DESC LIMIT 3""")
        for i in c.fetchall():
            print(f'id: {i[0]}, {i[1]}: {i[-1]}')
                  
# 4 Найти студентов, которые записались хотя бы на один курс, но не оплатили ни одного (status = )
def students_no_paid_course():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""SELECT s.id, s.name FROM students s WHERE s.id IN (SELECT e.student_id FROM enrollments e) AND s.id NOT IN (SELECT e.student_id FROM enrollments e JOIN payments p ON e.id = p.enrollment_id WHERE p.status = 'paid')""")
        for i in c.fetchall():
            print(f'{i[0]}, {i[-1]}')

# 5 Вывести список категорий курсов и количество студентов в каждой категории.
def category_and_students():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""SELECT c.category, COUNT(e.course_id) AS total_students FROM enrollments e JOIN courses c ON e.course_id = c.id GROUP BY c.category ORDER BY total_students DESC""")
        for i in c.fetchall():
            print(f'{i[0]} | Count = {i[-1]}')

# 6 Найти среднюю сумму оплат на курс.
def avg_price():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""SELECT c.title, AVG(p.amount) AS avg_price FROM enrollments e JOIN courses c ON e.course_id = c.id JOIN payments p ON e.id = p.enrollment_id AND p.status = 'paid' GROUP BY c.title ORDER BY avg_price DESC""")
        for i in c.fetchall():
            print(f'{i[0]} - {i[-1]}')

# 7 Показать последние 5 оплат с именем студента и названием курса.
def last_5_paid():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        c.execute("""SELECT s.id, s.name, c.title FROM payments p JOIN enrollments e ON p.enrollment_id = e.id AND p.status = 'paid' JOIN students s ON e.student_id = s.id JOIN courses c ON e.course_id = c.id ORDER BY e.id LIMIT 5""")
        for i in c.fetchall():
            print(f'id: {i[0]} | {i[1]} | {i[-1]}')

# 8 Вывести студентов, которые записаны более чем на 1 курс.
def students_cours_two():
    with sqlite3.connect('my_data.db') as conn:
        c = conn.cursor()
        # c.execute("""SELECT s.name, COUNT(e.student_id) AS count_s FROM students s JOIN enrollments e ON s.id = e.student_id GROUP BY s.name HAVING count_s > 1""")
        c.execute("""SELECT s.id, s.name, COUNT(e.student_id) AS count_s FROM students s JOIN enrollments e ON s.id = e.student_id GROUP BY s.name HAVING count_s > 1""")
        for i in c.fetchall():
            print(f'id: {i[0]} - {i[1]}, Посещает {i[-1]}')


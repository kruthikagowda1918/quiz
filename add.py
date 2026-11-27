
from flask import Flask, render_template, request, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "quiz-project-secret-key"


# MySQL connection
import os

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", 4000)),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )
# Quiz questions
questions = [
    {
        "question": "What does DBMS stand for?",
        "options": [
            "Data Backup Management System",
            "Database Management System",
            "Digital Base Management Service",
            "Data Building Machine System"
        ],
        "answer": "b"
    },
    {
        "question": "Which of the following is a DBMS?",
        "options": ["MySQL", "HTML", "CSS", "Python"],
        "answer": "a"
    },
    {
        "question": "Which SQL command is used to retrieve data?",
        "options": ["INSERT", "DELETE", "SELECT", "UPDATE"],
        "answer": "c"
    },
    {
        "question": "Which key uniquely identifies each row in a table?",
        "options": ["Foreign key", "Primary key", "Duplicate key", "Secondary key"],
        "answer": "b"
    },
    {
        "question": "Which SQL command adds a new row to a table?",
        "options": ["INSERT", "SELECT", "DROP", "ALTER"],
        "answer": "a"
    },
    {
        "question": "What does SQL stand for?",
        "options": [
            "Simple Question Language",
            "Structured Query Language",
            "System Query Link",
            "Sequential Query Logic"
        ],
        "answer": "b"
    },
    {
        "question": "Which SQL command removes a table from a database?",
        "options": ["DELETE", "REMOVE", "DROP", "CLEAR"],
        "answer": "c"
    },
    {
        "question": "Which key establishes a relationship between two tables?",
        "options": ["Primary key", "Foreign key", "Candidate key", "Super key"],
        "answer": "b"
    },
    {
        "question": "Which SQL command changes existing data in a table?",
        "options": ["UPDATE", "CREATE", "SELECT", "SHOW"],
        "answer": "a"
    },
    {
        "question": "Which SQL clause is used to filter rows?",
        "options": ["ORDER BY", "WHERE", "GROUP BY", "JOIN"],
        "answer": "b"
    },
    {
        "question": "What is a collection of related data called?",
        "options": ["Database", "Program", "Compiler", "Network"],
        "answer": "a"
    },
    {
        "question": "Which of these is a DDL command?",
        "options": ["INSERT", "UPDATE", "CREATE", "SELECT"],
        "answer": "c"
    },
    {
        "question": "Which normal form removes partial dependency?",
        "options": ["1NF", "2NF", "3NF", "BCNF"],
        "answer": "b"
    },
    {
        "question": "Which SQL function counts rows?",
        "options": ["SUM()", "COUNT()", "TOTAL()", "NUMBER()"],
        "answer": "b"
    },
    {
        "question": "Which command is used to change a table's structure?",
        "options": ["ALTER", "SELECT", "INSERT", "COMMIT"],
        "answer": "a"
    }
]


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Login page
@app.route("/login")
def login():
    return render_template("login.html")


# Save student details and start quiz
@app.route("/start", methods=["POST"])
def start_quiz():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    semester = request.form.get("semester", "").strip()
    section = request.form.get("section", "").strip()

    if not all([name, email, semester, section]):
        return "Please fill in all student details."

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """INSERT INTO students
            (name, email, semester, section)
            VALUES (%s, %s, %s, %s)""",
            (name, email, semester, section)
        )

        connection.commit()
        student_id = cursor.lastrowid

    finally:
        cursor.close()
        connection.close()

    session["student_id"] = student_id
    session["student"] = {
        "name": name,
        "email": email,
        "semester": semester,
        "section": section
    }

    return render_template("quiz.html", questions=questions)


# Submit quiz and save results
@app.route("/submit", methods=["POST"])
def submit_quiz():
    if "student_id" not in session:
        return "Please login first."

    correct = 0
    attempted = 0

    for i, question in enumerate(questions, start=1):
        answer = request.form.get(f"q{i}")

        if answer:
            attempted += 1

        if answer == question["answer"]:
            correct += 1

    total = len(questions)
    wrong = attempted - correct
    unanswered = total - attempted
    score = correct

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """INSERT INTO quiz_results
            (student_id, total_questions, attempted,
             correct_answers, wrong_answers, unanswered, score)
            VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (
                session["student_id"],
                total,
                attempted,
                correct,
                wrong,
                unanswered,
                score
            )
        )

        connection.commit()

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "result.html",
        student=session.get("student", {}),
        total=total,
        attempted=attempted,
        correct=correct,
        wrong=wrong,
        unanswered=unanswered,
        score=score
    )


if __name__ == "__main__":
    app.run(debug=True)

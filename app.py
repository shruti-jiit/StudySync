from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import date, datetime, timedelta
import os

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = os.path.join(os.path.dirname(__file__), "studysync.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            daily_hours REAL NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            difficulty INTEGER NOT NULL DEFAULT 2,
            estimated_hours REAL NOT NULL DEFAULT 1,
            completed INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic_id INTEGER NOT NULL,
            study_date TEXT NOT NULL,
            duration REAL NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(topic_id) REFERENCES topics(id) ON DELETE CASCADE
        );
        """)

init_db()

def dashboard_data():
    with get_db() as db:
        subjects = db.execute("""
            SELECT s.*, COUNT(t.id) AS topic_count,
            SUM(CASE WHEN t.completed=1 THEN 1 ELSE 0 END) AS completed_count
            FROM subjects s LEFT JOIN topics t ON s.id=t.subject_id
            GROUP BY s.id ORDER BY s.exam_date
        """).fetchall()
        topics = db.execute("""
            SELECT t.*, s.name AS subject_name, s.exam_date
            FROM topics t JOIN subjects s ON t.subject_id=s.id
            WHERE t.completed=0 ORDER BY s.exam_date, t.difficulty DESC
        """).fetchall()
    total = sum(x["topic_count"] for x in subjects)
    completed = sum(x["completed_count"] or 0 for x in subjects)
    return subjects, topics, total, completed

@app.route("/")
def index():
    subjects, pending, total, completed = dashboard_data()
    return render_template("index.html", subjects=subjects, pending=pending,
                           total=total, completed=completed, today=date.today())

@app.route("/subjects/add", methods=["POST"])
def add_subject():
    name = request.form.get("name", "").strip()
    exam_date = request.form.get("exam_date", "")
    hours = request.form.get("daily_hours", "1")
    try:
        hours = float(hours)
        if not name or not exam_date or hours <= 0 or hours > 16:
            raise ValueError()
        date.fromisoformat(exam_date)
    except ValueError:
        flash("Enter a subject, valid exam date, and study hours between 0 and 16.", "error")
        return redirect(url_for("index"))
    with get_db() as db:
        db.execute("INSERT INTO subjects(name, exam_date, daily_hours) VALUES(?,?,?)",
                   (name, exam_date, hours))
    flash("Subject added!", "success")
    return redirect(url_for("index"))

@app.route("/subjects/<int:subject_id>/topics/add", methods=["POST"])
def add_topic(subject_id):
    name = request.form.get("name", "").strip()
    difficulty = request.form.get("difficulty", "2")
    hours = request.form.get("estimated_hours", "1")
    try:
        difficulty = int(difficulty)
        hours = float(hours)
        if not name or difficulty not in (1, 2, 3) or hours <= 0 or hours > 100:
            raise ValueError()
    except ValueError:
        flash("Check topic name, difficulty, and estimated hours.", "error")
        return redirect(url_for("index"))
    with get_db() as db:
        exists = db.execute("SELECT id FROM subjects WHERE id=?", (subject_id,)).fetchone()
        if not exists:
            flash("Subject not found.", "error")
            return redirect(url_for("index"))
        db.execute("INSERT INTO topics(subject_id,name,difficulty,estimated_hours) VALUES(?,?,?,?)",
                   (subject_id, name, difficulty, hours))
    flash("Topic added!", "success")
    return redirect(url_for("index"))

@app.route("/topics/<int:topic_id>/complete", methods=["POST"])
def complete_topic(topic_id):
    with get_db() as db:
        db.execute("UPDATE topics SET completed=1 WHERE id=?", (topic_id,))
    flash("Great work! Topic marked complete.", "success")
    return redirect(url_for("index"))

@app.route("/topics/<int:topic_id>/undo", methods=["POST"])
def undo_topic(topic_id):
    with get_db() as db:
        db.execute("UPDATE topics SET completed=0 WHERE id=?", (topic_id,))
    flash("Topic moved back to pending.", "success")
    return redirect(url_for("index"))

@app.route("/subjects/<int:subject_id>/delete", methods=["POST"])
def delete_subject(subject_id):
    with get_db() as db:
        db.execute("DELETE FROM subjects WHERE id=?", (subject_id,))
    flash("Subject and its topics deleted.", "success")
    return redirect(url_for("index"))

@app.route("/plan")
def plan():
    # Simple priority-based plan: nearest exam first, harder topics first.
    with get_db() as db:
        topics = db.execute("""
            SELECT t.*, s.name AS subject_name, s.exam_date, s.daily_hours
            FROM topics t JOIN subjects s ON s.id=t.subject_id
            WHERE t.completed=0
        """).fetchall()
    today = date.today()
    ranked = []
    for t in topics:
        days_left = max((date.fromisoformat(t["exam_date"]) - today).days, 0)
        urgency = 1 / (days_left + 1)
        score = urgency * 5 + t["difficulty"] * 1.5 + (1 / max(t["estimated_hours"], .25))
        ranked.append((score, t, days_left))
    ranked.sort(key=lambda item: item[0], reverse=True)
    # Build a practical one-day plan up to 4 hours; user can adjust sessions.
    available = 4.0
    tasks = []
    for score, topic, days_left in ranked:
        if available <= 0:
            break
        duration = min(float(topic["estimated_hours"]), 1.0, available)
        tasks.append({"topic": topic, "days_left": days_left, "duration": duration, "score": score})
        available -= duration
    return render_template("plan.html", tasks=tasks, total_hours=4.0-available, today=today)

@app.route("/plan/refresh", methods=["POST"])
def refresh_plan():
    flash("Your plan is refreshed from your current subjects and pending topics.", "success")
    return redirect(url_for("plan"))

if __name__ == "__main__":
    app.run(debug=True)

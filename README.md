# StudySync Hackathon MVP

A beginner-friendly Flask + SQLite study planner. It lets students add subjects, exam dates and syllabus topics, track completion, generate a priority-based daily plan, and manage a weekly timetable.

## Features
- Add subjects with exam dates and daily study-hour targets
- Live exam countdown on the dashboard
- Add syllabus topics with difficulty and estimated duration
- Dashboard with overall and subject-wise visual progress bars
- Mark topics completed and update progress
- Generate a daily plan prioritizing closer exams, difficult topics, and shorter tasks
- Add study sessions to a Monday–Sunday weekly timetable
- Reschedule missed, unfinished sessions to today or a future date
- SQLite database is created automatically

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment:
   - Windows: `py -m venv .venv` then `\.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Start app: `python app.py`
6. Open http://127.0.0.1:5000 in your browser.

## Suggested demo
1. Add Mathematics (exam in 4 days), Electronics (exam in 6 days), and Programming (exam in 10 days).
2. Add 3–4 topics per subject with different difficulty and duration.
3. Show the exam countdown and subject progress chart on the dashboard.
4. Open Weekly timetable and add sessions on different days.
5. Change a session's date to a past date in the database only if demonstrating a missed session; then reschedule it from the dashboard. (Normal UI only allows scheduling today or in the future.)
6. Generate a study plan and mark topics complete.

## Notes
- This is an MVP, not a production system. It has no user accounts or multi-user authentication.
- The daily plan is capped at four hours.
- Weekly sessions are added manually; this MVP does not auto-fill a timetable from availability.
- Before public deployment, set a secure `SECRET_KEY`, turn off debug mode, and use a managed database if needed.

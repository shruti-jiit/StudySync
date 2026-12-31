# StudySync Hackathon MVP

A beginner-friendly Flask + SQLite study planner. It lets students add subjects, exam dates and syllabus topics, track completion, and generate a priority-based daily plan.

## Features
- Add subjects with exam dates and daily study-hour targets
- Add syllabus topics with difficulty and estimated duration
- Dashboard with topic completion progress
- Mark topics completed
- Generate a daily plan prioritizing closer exams, difficult topics, and shorter tasks
- SQLite database is created automatically

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Create a virtual environment (recommended):
   - Windows: `py -m venv .venv`
   - Windows PowerShell: `.\.venv\Scripts\Activate.ps1`
   - macOS/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Start app: `python app.py`
6. Open http://127.0.0.1:5000 in your browser.

## Suggested demo
1. Add Mathematics (exam in 4 days), Electronics (exam in 6 days), and Programming (exam in 10 days).
2. Add 3–4 topics per subject with different difficulty and duration.
3. Show dashboard progress.
4. Click Generate Study Plan and explain why urgent/hard topics appear first.
5. Mark a topic done, return to dashboard, and show updated progress.

## Important limitations / next improvements
- This is an MVP, not a production system.
- No accounts or multi-user authentication yet.
- The planner generates a short daily plan capped at 4 hours; adjust this in `app.py` if needed.
- `daily_hours` is saved per subject but the starter algorithm currently uses a single 4-hour daily planning cap.
- Before public deployment, set a secure secret key, turn off debug mode, and use a managed database if needed.

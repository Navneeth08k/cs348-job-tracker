# CS348 Project: Job Application Tracker

A web app for tracking job applications, built with **Python, Flask and SQLite**. All database access is plain SQL through Python's built-in `sqlite3` module, using `?` parameters.

- **Requirement 1 (add / edit / delete):** the Applications pages. Saving an application also updates its rows in the supporting `ApplicationTags` table.
- **Requirement 2 (report):** the Report page. You filter by company, status, tag, date range and salary range, and it shows totals, response rate, average and range of salary, a breakdown by status, and the matching applications.
- Every dropdown and checkbox list is loaded from the database: `get_companies()`, `get_statuses()` and `get_tags()` in `app.py`.

See [DATABASE_DESIGN.md](DATABASE_DESIGN.md) for the tables, keys and indexes, and [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for the Stage 2 demo walkthrough.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Open http://127.0.0.1:5001 in your browser. The app uses port 5001 because macOS's AirPlay Receiver uses port 5000.

The first time it runs, the app creates `jobtracker.db` and loads the sample data. To reset the database to the sample data at any time:

```bash
python db.py
```

## Files

| File | What it is |
|---|---|
| `app.py` | Flask routes and all SQL for Requirements 1 and 2 |
| `db.py` | Opens the SQLite connection (with foreign keys on) and creates or resets the database |
| `schema.sql` | CREATE TABLE statements, keys, constraints and indexes |
| `seed.sql` | Sample data |
| `templates/` | HTML pages (Jinja templates) |
| `static/style.css` | Styling |

## AI Usage

- **Tools used:** Claude Code (Anthropic, Claude Opus 5.5 model).
- **What the AI helped with:** suggesting the schema based on the app idea I chose; writing the first versions of `schema.sql`, `seed.sql` (sample data), the Flask routes in `app.py`, the HTML templates and the CSS; writing automated checks for add/edit/delete and the report; drafting this README, `DATABASE_DESIGN.md` and `DEMO_SCRIPT.md`.
- **How I verified the output:** I went through each part of the code until I could explain it, and tested add, edit, delete and the report myself while recording the demo.

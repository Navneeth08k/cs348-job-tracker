# Stage 2 Demo Script (aim for about 8–10 minutes)

The rubric items are in **bold**, so make sure each one gets clearly said on camera.

## Before you hit record
1. Reset the database so the numbers below match: `python db.py`
2. Start the app: `python app.py`, then open http://127.0.0.1:5001
3. Have your editor open with `schema.sql`, `app.py`, `templates/application_form.html` and `templates/report.html`.
4. Optional: open a second terminal running `sqlite3 jobtracker.db` so you can show rows directly in the database.

## 1. Intro (~30 s)
- The app is a job application tracker. Stack: Python, Flask, SQLite, and plain SQL through Python's `sqlite3` module, with every query using `?` parameters.

## 2. Database design (~1.5 min): **Database design, 10%**
- Open `schema.sql` and go table by table: primary keys, foreign keys, `ON DELETE CASCADE` on ApplicationTags, and the CHECK constraints.
- Explain the main table (Applications), the supporting many-to-many table (ApplicationTags), and the lookup tables (Companies, Statuses, Tags).
- Mention `PRAGMA foreign_keys = ON` in `db.py`, since SQLite needs it to enforce foreign keys.

## 3. Report BEFORE changes (~1 min): **Requirement 2, part 1**
Open **Report**:
- No filters: **22 applications, 54.5% response rate, $123,316 average salary.**
- Status = **Offer**: **2 applications** (Capital One, Epic Systems), $112,500 average.
- Company = **Salesforce**: **3 applications, 0.0% response rate.**
- Open "SQL filter used for this report" at the bottom to show the generated WHERE clause and the bound parameters.

## 4. Insert, update, delete (~2.5 min): **Requirement 1, 25%**
1. **Insert:** go to Add application and enter Salesforce, "Software Engineer", Offer, today's date, 135000, tags Backend and Referral. Save it, and the new row appears in the list.
   - Optional, in sqlite3: `SELECT * FROM ApplicationTags WHERE application_id = 23;` shows the two tag rows that were added to the supporting table.
2. **Update:** click Edit on Microsoft / Software Engineer (Online Assessment). Change the status to **Offer** and the salary to **155000**, tick **Referral**, and save.
3. **Delete:** delete Caterpillar / Software Engineer (Applied) and confirm.
   - Optional, in sqlite3: `SELECT * FROM ApplicationTags WHERE application_id = 7;` returns nothing, because the cascade removed its tag rows too.

## 5. Report AFTER changes (~1 min): **Requirement 2, 25%**
Run the same three reports again:
- No filters: **22 applications** (one added, one deleted), **59.1% response rate**, **$125,684 average.**
- Status = Offer: **4 applications**, $128,750 average.
- Company = Salesforce: **4 applications, 25.0% response rate.**
- Try one more combination, such as Tag = Data with a date range, to show that filters can be combined.

## 6. Dropdowns come from the database (~1 min): **Point c, 5%**
- In `app.py`, show `get_companies()`, `get_statuses()` and `get_tags()` with their SELECT queries.
- In `application_form.html` and `report.html`, show the `{% for company in companies %}` loops that build the `<option>`s.
- Live proof: in sqlite3 run `INSERT INTO Companies (name) VALUES ('Netflix');`, refresh the Add application page, and Netflix is now in the dropdown without any code change.

## 7. Code walkthrough (~2–3 min): **"Discuss the related source code"**
**Requirement 1** (`app.py`, the Requirement 1 section):
- `read_application_form()`: server-side validation.
- `new_application()`: the INSERT plus `save_application_tags()`, inside `with conn:` so both commit together or neither does.
- `edit_application()`: the UPDATE, and replacing the tag rows (delete them, then reinsert).
- `delete_application()`: the DELETE, with the cascade removing the tag rows.

**Requirement 2** (`report()`):
- Each filter adds a fixed SQL piece to `conditions` and its value to `params`. The user's input never goes into the SQL string itself.
- Three queries: summary statistics (COUNT, AVG, MIN/MAX, response rate from `is_response`), the GROUP BY status breakdown, and the matching rows.

## 8. Known limitations (~20 s)
The FAQ encourages acknowledging these.
- The salary filters leave out applications with an unknown salary.
- Companies and tags are only added through SQL for now. The assignment only requires add/edit/delete for one main table.
- It's single-user with no login.

## 9. AI usage (~30–45 s)
The course's AI policy says this must be discussed in the recorded demo. Cover the same three points as the README's "AI Usage" section:
- **Tool:** Claude Code (Anthropic, Claude Opus 5.5 model).
- **What it did:** wrote the schema, sample data, Flask routes and SQL, HTML templates and CSS, automated tests, and these docs, and explained the code to me.
- **How I verified it:** "I went through each part of the code until I could explain it, and tested add, edit, delete and the report myself while recording the demo."

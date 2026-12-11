# Stage 3 Demo Script (aim for 7–9 minutes; the limit is 5–10)

The rubric items are in **bold**. For each one, show the code on screen and say it out loud.

## Before you hit record
1. Reset the data: `python db.py`, then start the app with `python app.py` (http://127.0.0.1:5001).
2. Have your editor open with `app.py` and `schema.sql`.
3. Have a second terminal in the `Project/` folder, ready for the `sqlite3` commands in section 3.

## 0. Intro and changes since Stage 2 (~30 s)
- Same app as Stage 2: a job application tracker in Python, Flask and SQLite.
- Say what changed: only the report's **tag filter**. It used `EXISTS (...)` and now uses `IN (SELECT ...)`, so it uses the tag index (explained in section 3). The server also runs on port 5001.

## 1. SQL injection protection (~2 min): **7%**
**Show in `app.py`:**
- **Parameterized queries everywhere.** The SQL text has `?` placeholders, and the values travel separately in a tuple. Show the INSERT in `new_application()`, the UPDATE in `edit_application()`, and the DELETE in `delete_application()`.
  - Explain: SQLite receives the SQL and the values as two separate things, so whatever a user types is only ever treated as data, never as SQL.
- **The report's dynamic WHERE** (in `report()`). Each filter adds a fixed string like `"a.company_id = ?"` to `conditions` and the user's value to `params`. The f-string only inserts `where_sql`, which is built entirely from those fixed strings, so user input is never in the SQL text.
- **Input checks.** `type=int` on IDs, `parse_date()` for dates, and `read_application_form()` for the form. Bad input becomes `None` or an error message.
- Bonus (XSS, not SQL): Jinja escapes everything it prints, so typed text can't inject HTML.

**Show live:**
1. Add an application with the position title `x'); DROP TABLE Applications;--` and save it. It shows up as ordinary text in the list, and the table still works.
2. Open `http://127.0.0.1:5001/report?company_id=1%20OR%201%3D1` and show that it's ignored. Then open "SQL filter used for this report" to show that no filter was applied and no values were bound.

## 2. Transactions, concurrency and isolation (~2 min): **6%**
**Transactions (show the code):**
- `with conn:` in `new_application()`, `edit_application()` and `delete_application()`. Everything inside commits together, or rolls back together if anything fails.
- Example: adding an application inserts the Applications row **and** its ApplicationTags rows. If a tag ID were invalid, the foreign key fails and the application insert is rolled back too, so you never get an application missing its tags.

**Isolation level:**
- SQLite runs at **SERIALIZABLE**, its strongest level, and doesn't let you choose a weaker one in this setup. It allows one writer at a time, and other connections never see uncommitted changes.
- Python's `sqlite3` opens a transaction automatically before an INSERT, UPDATE or DELETE and commits when the `with` block ends.
- Why that's a good fit: the writes are tiny and quick, so waiting for the single writer costs nothing, and we get the strongest guarantee for free.

**What I tested** (scratch copy of the database, two connections):
- While connection A had an uncommitted write, connection B still read the **old** value. That means no dirty reads.
- While A held the write lock, B's attempt to write failed with `database is locked` after waiting (the default wait is 5 seconds).

**Known limitation (say this out loud, the FAQ encourages it):** the **lost update**.
- If two users open the same edit form and both save, the second save silently overwrites the first. I tested it: user A changed the status to Offer, then user B saved a stale form and the status went back to Interviewing.
- Fix idea, not implemented: add a `version` column and run `UPDATE ... WHERE application_id = ? AND version = ?`. If `rowcount` is 0, someone else changed it first, and the app shows a message.

## 3. Indexes (~2.5 min): **6%**
Run these in the second terminal to show that SQLite really uses the indexes (the tiny data set means timing wouldn't show a difference, so show the query plans):

```bash
sqlite3 jobtracker.db "EXPLAIN QUERY PLAN SELECT COUNT(*) FROM Applications a WHERE a.date_applied >= '2026-09-01' AND a.date_applied <= '2026-10-31';"
sqlite3 jobtracker.db "EXPLAIN QUERY PLAN SELECT COUNT(*) FROM Applications a WHERE a.company_id = 4;"
sqlite3 jobtracker.db "EXPLAIN QUERY PLAN SELECT COUNT(*) FROM Applications a WHERE a.status_id = 4;"
sqlite3 jobtracker.db "EXPLAIN QUERY PLAN SELECT COUNT(*) FROM Applications a WHERE a.application_id IN (SELECT application_id FROM ApplicationTags WHERE tag_id = 3);"
```

| Index | Query it supports | What the plan shows |
|---|---|---|
| `idx_applications_date` on Applications(date_applied) | The **report's "Applied from / to" filter**; also the Applications list, which is sorted by date | `SEARCH a USING COVERING INDEX idx_applications_date (date_applied>? AND date_applied<?)` |
| `idx_applications_company` on Applications(company_id) | The **report's Company filter** | `SEARCH a USING COVERING INDEX idx_applications_company (company_id=?)` |
| `idx_applications_status` on Applications(status_id) | The **report's Status filter** and the by-status counts | `SEARCH a USING COVERING INDEX idx_applications_status (status_id=?)` |
| `idx_applicationtags_tag` on ApplicationTags(tag_id) | The **report's Tag filter** | `SEARCH ApplicationTags USING INDEX idx_applicationtags_tag (tag_id=?)`, then a lookup of each matching application by its primary key |

What to say about the plans: `SEARCH ... USING INDEX` means SQLite jumps straight to the matching rows through the index, instead of `SCAN`, which would read every row. `COVERING INDEX` means the query only needed the indexed column, so SQLite didn't even have to open the table. In the real report, which also fetches the company, status and tags, the same indexes are used to find the rows.

**Indexes SQLite creates automatically** (mention them, because the FAQ says to support the dropdown queries):
- `UNIQUE(name)` on Companies and Tags serves the dropdown queries `ORDER BY name`.
- The composite primary key `(application_id, tag_id)` on ApplicationTags serves "get the tags for one application", used by the edit form and the tags column in the list.

**Be upfront about two things:**
- The Statuses dropdown sorts by `sort_order` with a small temporary sort. That table has 6 rows, so an index there wouldn't help.
- Why the tag filter changed since Stage 2: with the old `EXISTS` form, SQLite didn't use `idx_applicationtags_tag`. It scanned Applications and probed the primary key instead. The `IN (SELECT ...)` form starts from the tag, so the index is now used.

## 4. AI usage (~1 min): **6%**
- **Tool:** Claude Code (Anthropic, Claude Opus 5.5 and Sonnet 5.5 models).
- **What it did:** the schema and sample data, the Flask routes and SQL, the HTML and CSS, automated checks, and these docs. For Stage 3 it also ran the index analysis and concurrency tests, and explained the code to me.
- **How I verified it:** go through each part until you can explain it, and test it yourself. Say what you actually did. Running the `EXPLAIN QUERY PLAN` commands live, as in section 3, counts. The AI policy also wants you to check against the official docs, so skim these and say you did:
  - SQLite isolation: https://www.sqlite.org/isolation.html
  - SQLite locking: https://www.sqlite.org/lockingv3.html
  - SQLite foreign keys: https://www.sqlite.org/foreignkeys.html
  - Python's `sqlite3` transaction control: https://docs.python.org/3/library/sqlite3.html#transaction-control

## 5. Known limitations (~20 s)
- The lost update described in section 2.
- If the database is locked, the user gets a plain server error instead of a friendly message.
- The salary filters skip applications with no salary listed.
- Single-user, no login.
- Not deployed to a cloud provider (no extra credit).

## What to submit
1. The video.
2. The link to your code (GitHub).

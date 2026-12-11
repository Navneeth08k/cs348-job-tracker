import os
import sqlite3
from datetime import date, datetime

from flask import Flask, abort, flash, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret")  # needed for flash messages
app.teardown_appcontext(db.close_db)

if not os.path.exists(db.DB_PATH):
    db.init_db()


@app.template_filter("money")
def money(value):
    return "—" if value is None else f"${value:,.0f}"


def parse_date(text):
    """Return text as 'YYYY-MM-DD' if it is a valid date, otherwise None."""
    try:
        return datetime.strptime(text or "", "%Y-%m-%d").date().isoformat()
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Dropdown and checkbox data. Every choice list in the UI is built from these
# queries, so no companies, statuses, or tags are hard-coded in the HTML.
# ---------------------------------------------------------------------------

def get_companies():
    return db.get_db().execute(
        "SELECT company_id, name FROM Companies ORDER BY name"
    ).fetchall()


def get_statuses():
    return db.get_db().execute(
        "SELECT status_id, name FROM Statuses ORDER BY sort_order"
    ).fetchall()


def get_tags():
    return db.get_db().execute(
        "SELECT tag_id, name FROM Tags ORDER BY name"
    ).fetchall()


# One row per application with its company, status, and tags filled in.
# Used by the applications list and the report table.
APPLICATION_ROWS_SQL = """
    SELECT a.application_id, c.name AS company, a.position_title,
           s.name AS status, a.date_applied, a.salary,
           (SELECT GROUP_CONCAT(t.name, ', ' ORDER BY t.name)
              FROM ApplicationTags apptag
              JOIN Tags t ON t.tag_id = apptag.tag_id
             WHERE apptag.application_id = a.application_id) AS tags
      FROM Applications a
      JOIN Companies c ON c.company_id = a.company_id
      JOIN Statuses  s ON s.status_id  = a.status_id
"""


@app.route("/")
def index():
    return redirect(url_for("list_applications"))


# ---------------------------------------------------------------------------
# Requirement 1: add, edit, and delete applications (main table). Saving an
# application also rewrites its rows in ApplicationTags (supporting table).
# ---------------------------------------------------------------------------

@app.route("/applications")
def list_applications():
    rows = db.get_db().execute(
        APPLICATION_ROWS_SQL + " ORDER BY a.date_applied DESC, a.application_id DESC"
    ).fetchall()
    return render_template("applications.html", applications=rows)


def read_application_form():
    """Read and validate the add/edit form. Returns (values, errors)."""
    form = request.form
    values = {
        "company_id": form.get("company_id", type=int),
        "status_id": form.get("status_id", type=int),
        "position_title": form.get("position_title", "").strip(),
        "date_applied": form.get("date_applied", "").strip(),
        "salary": form.get("salary", "").strip(),
        "notes": form.get("notes", "").strip(),
        "tag_ids": form.getlist("tag_ids", type=int),
    }
    errors = []
    if values["company_id"] is None:
        errors.append("Choose a company.")
    if values["status_id"] is None:
        errors.append("Choose a status.")
    if not values["position_title"]:
        errors.append("Position title is required.")

    applied = parse_date(values["date_applied"])
    if applied is None:
        errors.append("Date applied must be a valid date.")
    else:
        values["date_applied"] = applied

    if values["salary"] == "":
        values["salary"] = None
    else:
        try:
            values["salary"] = int(values["salary"])
            if values["salary"] < 0:
                errors.append("Salary can't be negative.")
        except ValueError:
            errors.append("Salary must be a whole number of dollars.")
    return values, errors


def save_application_tags(conn, application_id, tag_ids):
    """Replace one application's rows in ApplicationTags with tag_ids."""
    conn.execute("DELETE FROM ApplicationTags WHERE application_id = ?", (application_id,))
    conn.executemany(
        "INSERT INTO ApplicationTags (application_id, tag_id) VALUES (?, ?)",
        [(application_id, tag_id) for tag_id in set(tag_ids)],
    )


def render_application_form(values, heading):
    return render_template(
        "application_form.html",
        values=values,
        heading=heading,
        companies=get_companies(),
        statuses=get_statuses(),
        tags=get_tags(),
    )


@app.route("/applications/new", methods=["GET", "POST"])
def new_application():
    if request.method == "GET":
        values = {"company_id": None, "status_id": None, "position_title": "",
                  "date_applied": date.today().isoformat(), "salary": None,
                  "notes": "", "tag_ids": []}
        return render_application_form(values, "Add application")

    values, errors = read_application_form()
    if not errors:
        conn = db.get_db()
        try:
            with conn:  # one transaction: the application and its tags are saved together or not at all
                cur = conn.execute(
                    """INSERT INTO Applications
                           (company_id, status_id, position_title, date_applied, salary, notes)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (values["company_id"], values["status_id"], values["position_title"],
                     values["date_applied"], values["salary"], values["notes"] or None),
                )
                save_application_tags(conn, cur.lastrowid, values["tag_ids"])
            flash("Application added.")
            return redirect(url_for("list_applications"))
        except sqlite3.IntegrityError:
            errors.append("That company, status, or tag doesn't exist anymore. Reload and try again.")

    for message in errors:
        flash(message, "error")
    return render_application_form(values, "Add application")


@app.route("/applications/<int:application_id>/edit", methods=["GET", "POST"])
def edit_application(application_id):
    conn = db.get_db()
    row = conn.execute(
        "SELECT * FROM Applications WHERE application_id = ?", (application_id,)
    ).fetchone()
    if row is None:
        abort(404)
    heading = f"Edit application #{application_id}"

    if request.method == "GET":
        values = dict(row)
        values["tag_ids"] = [r["tag_id"] for r in conn.execute(
            "SELECT tag_id FROM ApplicationTags WHERE application_id = ?", (application_id,)
        )]
        return render_application_form(values, heading)

    values, errors = read_application_form()
    if not errors:
        try:
            with conn:  # update the application and replace its tags in one transaction
                conn.execute(
                    """UPDATE Applications
                          SET company_id = ?, status_id = ?, position_title = ?,
                              date_applied = ?, salary = ?, notes = ?
                        WHERE application_id = ?""",
                    (values["company_id"], values["status_id"], values["position_title"],
                     values["date_applied"], values["salary"], values["notes"] or None,
                     application_id),
                )
                save_application_tags(conn, application_id, values["tag_ids"])
            flash("Application updated.")
            return redirect(url_for("list_applications"))
        except sqlite3.IntegrityError:
            errors.append("That company, status, or tag doesn't exist anymore. Reload and try again.")

    for message in errors:
        flash(message, "error")
    return render_application_form(values, heading)


@app.route("/applications/<int:application_id>/delete", methods=["POST"])
def delete_application(application_id):
    conn = db.get_db()
    with conn:
        # ON DELETE CASCADE also removes this application's ApplicationTags rows.
        cur = conn.execute("DELETE FROM Applications WHERE application_id = ?", (application_id,))
    if cur.rowcount == 0:
        abort(404)
    flash("Application deleted.")
    return redirect(url_for("list_applications"))


# ---------------------------------------------------------------------------
# Requirement 2: report. The user picks filters; the page shows summary
# statistics, a breakdown by status, and the matching applications.
# ---------------------------------------------------------------------------

@app.route("/report")
def report():
    args = request.args
    filters = {
        "company_id": args.get("company_id", type=int),
        "status_id": args.get("status_id", type=int),
        "tag_id": args.get("tag_id", type=int),
        "date_from": parse_date(args.get("date_from")),
        "date_to": parse_date(args.get("date_to")),
        "min_salary": args.get("min_salary", type=int),
        "max_salary": args.get("max_salary", type=int),
    }

    # Build the WHERE clause from fixed pieces of SQL. The user's values never
    # go into the SQL text; they go into `params` and get bound to the ? marks.
    conditions, params = [], []
    if filters["company_id"] is not None:
        conditions.append("a.company_id = ?")
        params.append(filters["company_id"])
    if filters["status_id"] is not None:
        conditions.append("a.status_id = ?")
        params.append(filters["status_id"])
    if filters["tag_id"] is not None:
        # Starts from the tag side, so this uses idx_applicationtags_tag.
        conditions.append("a.application_id IN (SELECT application_id FROM ApplicationTags WHERE tag_id = ?)")
        params.append(filters["tag_id"])
    if filters["date_from"]:
        conditions.append("a.date_applied >= ?")
        params.append(filters["date_from"])
    if filters["date_to"]:
        conditions.append("a.date_applied <= ?")
        params.append(filters["date_to"])
    if filters["min_salary"] is not None:
        conditions.append("a.salary >= ?")
        params.append(filters["min_salary"])
    if filters["max_salary"] is not None:
        conditions.append("a.salary <= ?")
        params.append(filters["max_salary"])
    where_sql = "WHERE " + " AND ".join(conditions) if conditions else ""

    conn = db.get_db()
    summary = conn.execute(f"""
        SELECT COUNT(*)                                        AS total,
               COUNT(DISTINCT a.company_id)                    AS companies,
               ROUND(100.0 * SUM(s.is_response) / COUNT(*), 1) AS response_rate,
               ROUND(AVG(a.salary))                            AS avg_salary,
               MIN(a.salary)                                   AS min_salary,
               MAX(a.salary)                                   AS max_salary
          FROM Applications a
          JOIN Statuses s ON s.status_id = a.status_id
          {where_sql}
    """, params).fetchone()

    by_status = conn.execute(f"""
        SELECT s.name AS status, COUNT(*) AS count
          FROM Applications a
          JOIN Statuses s ON s.status_id = a.status_id
          {where_sql}
         GROUP BY s.status_id
         ORDER BY s.sort_order
    """, params).fetchall()

    rows = conn.execute(
        APPLICATION_ROWS_SQL + f" {where_sql} ORDER BY a.date_applied DESC, a.application_id DESC",
        params,
    ).fetchall()

    return render_template(
        "report.html",
        filters=filters,
        companies=get_companies(),
        statuses=get_statuses(),
        tags=get_tags(),
        summary=summary,
        by_status=by_status,
        applications=rows,
        where_sql=where_sql,
        params=params,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5001)  # 5000 is taken by AirPlay Receiver on macOS

"""Project management: projects, people, tasks and reporting."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS people (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL, title TEXT NOT NULL,
    assignee_id INTEGER, hours REAL DEFAULT 0, state TEXT NOT NULL DEFAULT 'open', due TEXT);
"""
PAGE_SIZE = 80


def init(db):
    db.executescript(SCHEMA)


def add_project(db, name):
    return db.execute("INSERT INTO projects (name) VALUES (?)", (name,)).lastrowid


def add_person(db, name):
    return db.execute("INSERT INTO people (name) VALUES (?)", (name,)).lastrowid


def add_task(db, project_id, title, assignee_id=None, hours=0, due=None):
    return db.execute("INSERT INTO tasks (project_id, title, assignee_id, hours, due) VALUES (?, ?, ?, ?, ?)",
                      (project_id, title, assignee_id, hours, due)).lastrowid


def assign(db, task_id, person_id):
    db.execute("UPDATE tasks SET assignee_id = ? WHERE id = ?", (person_id, task_id))


def close_task(db, task_id):
    db.execute("UPDATE tasks SET state = 'done' WHERE id = ?", (task_id,))


def task_list(db, project_id, page=1):
    """One page of a project's tasks, for the list screen."""
    rows = db.execute("SELECT t.id, t.title, p.name, t.state FROM tasks t LEFT JOIN people p ON p.id = t.assignee_id "
                      "WHERE t.project_id = ? ORDER BY t.id LIMIT ? OFFSET ?",
                      (project_id, PAGE_SIZE, (page - 1) * PAGE_SIZE))
    return [dict(zip(("id", "title", "assignee", "state"), r)) for r in rows]


def my_tasks(db, person_id):
    rows = db.execute("SELECT title FROM tasks WHERE assignee_id = ? AND state = 'open' "
                      "ORDER BY due IS NULL, due, id", (person_id,))
    return [r[0] for r in rows]


def task_figures(db):
    """The totals shown at the top of the task analysis report."""
    tasks, done, hours = db.execute("SELECT COUNT(*), COALESCE(SUM(state = 'done'), 0), COALESCE(SUM(hours), 0) "
                                    "FROM tasks").fetchone()
    return {"tasks": tasks, "done": done, "hours": hours}


def overdue(db, today):
    rows = db.execute("SELECT title FROM tasks WHERE state = 'open' AND due < ? ORDER BY due, id", (today,))
    return [r[0] for r in rows]


REPORT_ROWS = 200


def open_task_report(db, project_id=None):
    """Task figures by project and person. When that is too much to read, one row per project
    (assignee None); pass a project_id to see the people in it."""
    rows = db.execute("SELECT j.name, COALESCE(p.name, 'Unassigned'), COUNT(*), SUM(t.hours) FROM tasks t "
                      "JOIN projects j ON j.id = t.project_id LEFT JOIN people p ON p.id = t.assignee_id "
                      "WHERE ? IS NULL OR t.project_id = ? "
                      "GROUP BY j.id, p.id ORDER BY j.name, j.id, p.name IS NULL, p.name", (project_id, project_id)).fetchall()
    if project_id is None and len(rows) > REPORT_ROWS:
        rows = db.execute("SELECT j.name, NULL, COUNT(*), SUM(t.hours) FROM tasks t JOIN projects j "
                          "ON j.id = t.project_id GROUP BY j.id ORDER BY j.name, j.id").fetchall()
    return [dict(zip(("project", "assignee", "tasks", "hours"), r)) for r in rows]

"""
Taskly — A simple Task Manager with Login/Signup
==================================================
Built with Flask + SQLite. Beginner-friendly.
"""

# ── 1. Imports ──────────────────────────────────────────
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session
)
import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

# ── 2. App setup ────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "change-this-to-something-random"

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taskly.db")


# ── 3. Database helpers ─────────────────────────────────
def get_db():
    """Return a database connection with dict-like rows."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT NOT NULL,
            email    TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS tasks (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            title      TEXT NOT NULL,
            completed  BOOLEAN NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)
    conn.commit()
    conn.close()


init_db()


# ── 4. Login-required decorator ─────────────────────────
def login_required(f):
    """Redirect to login page if user is not logged in."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


# ── 5. Auth routes ──────────────────────────────────────

@app.route("/signup", methods=["GET", "POST"])
def signup():
    """Register a new user."""
    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Basic validation
        if not name or not email or not password:
            flash("All fields are required.", "warning")
            return redirect(url_for("signup"))

        if len(password) < 4:
            flash("Password must be at least 4 characters.", "warning")
            return redirect(url_for("signup"))

        conn = get_db()
        existing = conn.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()

        if existing:
            conn.close()
            flash("Email already registered. Please log in.", "warning")
            return redirect(url_for("login"))

        # Hash the password and save
        hashed = generate_password_hash(password)
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed),
        )
        conn.commit()
        conn.close()

        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log in an existing user."""
    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"]   = user["id"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid email or password.", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Log out the current user."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# ── 6. Task routes (protected) ──────────────────────────

@app.route("/")
@login_required
def index():
    """Home page — show the logged-in user's tasks."""
    conn = get_db()
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id = ? ORDER BY completed ASC, created_at DESC",
        (session["user_id"],),
    ).fetchall()
    conn.close()

    total = len(tasks)
    done  = sum(1 for t in tasks if t["completed"])

    return render_template("index.html", tasks=tasks, total=total, done=done)


@app.route("/add", methods=["POST"])
@login_required
def add_task():
    """Add a new task."""
    title = request.form.get("title", "").strip()

    if not title:
        flash("Task cannot be empty!", "warning")
    else:
        conn = get_db()
        conn.execute(
            "INSERT INTO tasks (user_id, title, created_at) VALUES (?, ?, ?)",
            (session["user_id"], title, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        conn.commit()
        conn.close()
        flash("Task added!", "success")

    return redirect(url_for("index"))


@app.route("/complete/<int:task_id>")
@login_required
def complete_task(task_id):
    """Toggle task completed / not completed."""
    conn = get_db()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"]),
    ).fetchone()

    if task:
        new_status = 0 if task["completed"] else 1
        conn.execute("UPDATE tasks SET completed = ? WHERE id = ?", (new_status, task_id))
        conn.commit()

    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>")
@login_required
def delete_task(task_id):
    """Delete a task."""
    conn = get_db()
    conn.execute(
        "DELETE FROM tasks WHERE id = ? AND user_id = ?",
        (task_id, session["user_id"]),
    )
    conn.commit()
    conn.close()
    flash("Task deleted.", "info")
    return redirect(url_for("index"))


@app.route("/clear-completed")
@login_required
def clear_completed():
    """Delete all completed tasks for current user."""
    conn = get_db()
    conn.execute(
        "DELETE FROM tasks WHERE user_id = ? AND completed = 1",
        (session["user_id"],),
    )
    conn.commit()
    conn.close()
    flash("Completed tasks cleared!", "info")
    return redirect(url_for("index"))


# ── 7. Run ──────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, port=5000)
"""
Todo CRUD App — Flask + SQLite
A simple todo list application with both Web UI and REST API.
"""

import sqlite3
import os
from datetime import datetime
from flask import Flask, request, jsonify, render_template, redirect, url_for

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "todos.db")


def get_db():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Initialize the database with the todos table."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now')),
                updated_at TEXT DEFAULT (datetime('now'))
            )
        """)


# ─── Web UI Routes ────────────────────────────────────────────────────


@app.route("/")
def index():
    """Render the main Todo list page."""
    with get_db() as conn:
        todos = conn.execute(
            "SELECT * FROM todos ORDER BY completed ASC, created_at DESC"
        ).fetchall()
    return render_template("index.html", todos=todos)


@app.route("/add", methods=["POST"])
def add_todo():
    """Add a new todo via web form."""
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not title:
        return redirect(url_for("index"))

    with get_db() as conn:
        conn.execute(
            "INSERT INTO todos (title, description) VALUES (?, ?)",
            (title, description),
        )
    return redirect(url_for("index"))


@app.route("/toggle/<int:todo_id>")
def toggle_todo(todo_id):
    """Toggle a todo's completed status."""
    with get_db() as conn:
        conn.execute(
            "UPDATE todos SET completed = NOT completed, updated_at = datetime('now') WHERE id = ?",
            (todo_id,),
        )
    return redirect(url_for("index"))


@app.route("/delete/<int:todo_id>")
def delete_todo(todo_id):
    """Delete a todo."""
    with get_db() as conn:
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    return redirect(url_for("index"))


# ─── REST API Routes ──────────────────────────────────────────────────


@app.route("/api/todos", methods=["GET"])
def api_get_todos():
    """GET /api/todos — List all todos."""
    with get_db() as conn:
        todos = conn.execute(
            "SELECT * FROM todos ORDER BY created_at DESC"
        ).fetchall()
    return jsonify([dict(t) for t in todos])


@app.route("/api/todos/<int:todo_id>", methods=["GET"])
def api_get_todo(todo_id):
    """GET /api/todos/<id> — Get a single todo."""
    with get_db() as conn:
        todo = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
    if todo is None:
        return jsonify({"error": "Todo not found"}), 404
    return jsonify(dict(todo))


@app.route("/api/todos", methods=["POST"])
def api_create_todo():
    """POST /api/todos — Create a new todo."""
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "Title is required"}), 400

    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO todos (title, description) VALUES (?, ?)",
            (title, data.get("description", "")),
        )
        todo_id = cursor.lastrowid
        todo = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
    return jsonify(dict(todo)), 201


@app.route("/api/todos/<int:todo_id>", methods=["PUT"])
def api_update_todo(todo_id):
    """PUT /api/todos/<id> — Update an existing todo."""
    data = request.get_json(silent=True) or {}
    with get_db() as conn:
        todo = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if todo is None:
            return jsonify({"error": "Todo not found"}), 404

        title = data.get("title", todo["title"]).strip()
        description = data.get("description", todo["description"])
        completed = data.get("completed", todo["completed"])

        conn.execute(
            """UPDATE todos SET title = ?, description = ?,
               completed = ?, updated_at = datetime('now')
               WHERE id = ?""",
            (title, description, int(completed), todo_id),
        )
        todo = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
    return jsonify(dict(todo))


@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def api_delete_todo(todo_id):
    """DELETE /api/todos/<id> — Delete a todo."""
    with get_db() as conn:
        todo = conn.execute(
            "SELECT * FROM todos WHERE id = ?", (todo_id,)
        ).fetchone()
        if todo is None:
            return jsonify({"error": "Todo not found"}), 404
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    return jsonify({"message": "Todo deleted"}), 200


# ─── Startup ──────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)

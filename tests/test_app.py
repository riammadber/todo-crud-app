"""Tests for the Todo CRUD App."""

import json
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import app, DB_PATH, init_db


@pytest.fixture
def client():
    """Create a test client with a temporary database."""
    # Use a temp DB for tests
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    original_db_path = DB_PATH
    import app as app_module
    app_module.DB_PATH = db_path

    app.config["TESTING"] = True
    with app.test_client() as c:
        with app.app_context():
            init_db()
        yield c

    os.close(db_fd)
    os.unlink(db_path)
    app_module.DB_PATH = original_db_path


# ─── API Tests ────────────────────────────────────────────────────────


def test_api_create_todo(client):
    """POST /api/todos should create a new todo."""
    resp = client.post(
        "/api/todos",
        data=json.dumps({"title": "Test task", "description": "A test"}),
        content_type="application/json",
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["title"] == "Test task"
    assert data["description"] == "A test"
    assert data["completed"] == 0
    assert "id" in data


def test_api_create_todo_empty_title(client):
    """POST /api/todos with empty title should return 400."""
    resp = client.post(
        "/api/todos",
        data=json.dumps({"title": ""}),
        content_type="application/json",
    )
    assert resp.status_code == 400


def test_api_get_all_todos(client):
    """GET /api/todos should return all todos."""
    # Create two todos
    client.post("/api/todos", data=json.dumps({"title": "Task 1"}), content_type="application/json")
    client.post("/api/todos", data=json.dumps({"title": "Task 2"}), content_type="application/json")

    resp = client.get("/api/todos")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) == 2


def test_api_get_single_todo(client):
    """GET /api/todos/<id> should return a single todo."""
    create = client.post(
        "/api/todos",
        data=json.dumps({"title": "My task"}),
        content_type="application/json",
    ).get_json()

    resp = client.get(f"/api/todos/{create['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["title"] == "My task"


def test_api_get_todo_not_found(client):
    """GET /api/todos/<id> for non-existent todo should return 404."""
    resp = client.get("/api/todos/9999")
    assert resp.status_code == 404


def test_api_update_todo(client):
    """PUT /api/todos/<id> should update a todo."""
    create = client.post(
        "/api/todos",
        data=json.dumps({"title": "Original", "description": "Old desc"}),
        content_type="application/json",
    ).get_json()

    resp = client.put(
        f"/api/todos/{create['id']}",
        data=json.dumps({"title": "Updated", "completed": True}),
        content_type="application/json",
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["title"] == "Updated"
    assert data["completed"] == 1
    assert data["description"] == "Old desc"  # Should keep old value


def test_api_update_todo_not_found(client):
    """PUT /api/todos/<id> for non-existent todo should return 404."""
    resp = client.put(
        "/api/todos/9999",
        data=json.dumps({"title": "Nope"}),
        content_type="application/json",
    )
    assert resp.status_code == 404


def test_api_delete_todo(client):
    """DELETE /api/todos/<id> should delete a todo."""
    create = client.post(
        "/api/todos",
        data=json.dumps({"title": "Delete me"}),
        content_type="application/json",
    ).get_json()

    resp = client.delete(f"/api/todos/{create['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Todo deleted"

    # Verify it's gone
    resp = client.get(f"/api/todos/{create['id']}")
    assert resp.status_code == 404


def test_api_delete_todo_not_found(client):
    """DELETE /api/todos/<id> for non-existent todo should return 404."""
    resp = client.delete("/api/todos/9999")
    assert resp.status_code == 404


# ─── Web UI Tests ─────────────────────────────────────────────────────


def test_index_page(client):
    """GET / should render the index page."""
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Todo CRUD" in resp.data


def test_add_todo_via_web(client):
    """POST /add should create a todo and redirect."""
    resp = client.post("/add", data={"title": "Web task", "description": "From form"})
    assert resp.status_code == 302  # Redirect

    # Verify via API
    todos = client.get("/api/todos").get_json()
    titles = [t["title"] for t in todos]
    assert "Web task" in titles


def test_toggle_todo(client):
    """GET /toggle/<id> should toggle completed status."""
    create = client.post(
        "/api/todos",
        data=json.dumps({"title": "Toggle me"}),
        content_type="application/json",
    ).get_json()
    assert create["completed"] == 0

    client.get(f"/toggle/{create['id']}")

    todo = client.get(f"/api/todos/{create['id']}").get_json()
    assert todo["completed"] == 1


def test_delete_todo_via_web(client):
    """GET /delete/<id> should delete a todo and redirect."""
    create = client.post(
        "/api/todos",
        data=json.dumps({"title": "Delete me"}),
        content_type="application/json",
    ).get_json()

    resp = client.get(f"/delete/{create['id']}")
    assert resp.status_code == 302

    # Verify it's gone
    resp = client.get(f"/api/todos/{create['id']}")
    assert resp.status_code == 404

# 📋 Todo CRUD App

A simple **Todo CRUD** application built with **Flask + SQLite** — featuring both a **Web UI** and a **REST API**.

## Features

- ✅ Create, Read, Update, Delete todos
- 🌐 Clean web interface
- 🔌 RESTful API for programmatic access
- 🗄️ SQLite database (no setup needed)

## Quick Start

```bash
pip install -r requirements.txt
python app.py
```

Open **http://localhost:5000** in your browser.

## REST API

| Method   | Endpoint               | Description       |
| -------- | ---------------------- | ----------------- |
| `GET`    | `/api/todos`           | List all todos    |
| `GET`    | `/api/todos/<id>`      | Get a todo        |
| `POST`   | `/api/todos`           | Create a todo     |
| `PUT`    | `/api/todos/<id>`      | Update a todo     |
| `DELETE` | `/api/todos/<id>`      | Delete a todo     |

### Example

```bash
# Create
curl -X POST http://localhost:5000/api/todos \
  -H "Content-Type: application/json" \
  -d '{"title": "Learn Flask", "description": "Build cool stuff"}'

# List all
curl http://localhost:5000/api/todos
```

## Tests

```bash
pip install pytest requests
pytest tests/ -v
```

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from uuid import uuid4

from flask import Flask, redirect, render_template, request, url_for


app = Flask(__name__)
data_path = Path("todos.json")


@dataclass
class Todo:
  id: str
  title: str
  done: bool = False


def load_todos() -> list[Todo]:
  if not data_path.exists():
    return []
  with data_path.open("r", encoding="utf-8") as file:
    return [Todo(**item) for item in json.load(file)]


def save_todos(todos: list[Todo]) -> None:
  with data_path.open("w", encoding="utf-8") as file:
    json.dump([asdict(todo) for todo in todos], file, indent=2)


@app.route("/", methods=["GET"])
def index():
  todos = load_todos()
  open_count = sum(not todo.done for todo in todos)
  return render_template("index.html", todos=todos, open_count=open_count)


@app.route("/add", methods=["POST"])
def add_todo():
  title = request.form.get("title", "").strip()
  if title:
    todos = load_todos()
    todos.insert(0, Todo(id=str(uuid4()), title=title))
    save_todos(todos)
  return redirect(url_for("index"))


@app.route("/toggle/<todo_id>", methods=["POST"])
def toggle_todo(todo_id: str):
  todos = load_todos()
  for todo in todos:
    if todo.id == todo_id:
      todo.done = not todo.done
      break
  save_todos(todos)
  return redirect(url_for("index"))


@app.route("/delete/<todo_id>", methods=["POST"])
def delete_todo(todo_id: str):
  todos = [todo for todo in load_todos() if todo.id != todo_id]
  save_todos(todos)
  return redirect(url_for("index"))


if __name__ == "__main__":
  app.run(debug=True)

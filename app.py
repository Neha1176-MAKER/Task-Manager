from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT,
        status INTEGER,
        category TEXT,
        due_date TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    search = request.args.get('search', '')

    conn = get_db()
    if search:
        tasks = conn.execute("SELECT * FROM tasks WHERE task LIKE ?", ('%' + search + '%',)).fetchall()
    else:
        tasks = conn.execute("SELECT * FROM tasks").fetchall()

    total = len(tasks)
    completed = len([t for t in tasks if t['status'] == 1])
    pending = total - completed

    conn.close()

    return render_template("index.html",
                           tasks=tasks,
                           total=total,
                           completed=completed,
                           pending=pending,
                           today=str(date.today()))

@app.route('/add', methods=['POST'])
def add():
    task = request.form['task']
    category = request.form['category']
    due_date = request.form['due_date']

    conn = get_db()
    conn.execute("INSERT INTO tasks (task, status, category, due_date) VALUES (?,0,?,?)",
                 (task, category, due_date))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/complete/<int:id>')
def complete(id):
    conn = get_db()
    conn.execute("UPDATE tasks SET status=1 WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/undo/<int:id>')
def undo(id):
    conn = get_db()
    conn.execute("UPDATE tasks SET status=0 WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/edit/<int:id>', methods=['POST'])
def edit(id):
    task = request.form['task']
    category = request.form['category']
    due_date = request.form['due_date']

    conn = get_db()
    conn.execute("UPDATE tasks SET task=?, category=?, due_date=? WHERE id=?",
                 (task, category, due_date, id))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)
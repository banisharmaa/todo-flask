from flask import Flask, g, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

DATABASE = 'todo.db'
app = Flask(__name__)
app.secret_key = 'your-secret-key'

# DB helpers
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.connection.commit()
    cur.close()
    return (rv[0] if rv else None) if one else rv

# Routes
@app.route('/')
def index():
    filter_status = request.args.get('filter')
    filter_tag = request.args.get('tag')
    sql = "SELECT * FROM tasks"
    conditions = []
    args = []

    if filter_status == 'pending':
        conditions.append("done=0")
    elif filter_status == 'done':
        conditions.append("done=1")
    if filter_tag:
        conditions.append("tag=?")
        args.append(filter_tag)

    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY created_at DESC"

    tasks = query_db(sql, args)
    
    total_tasks = query_db("SELECT COUNT(*) as count FROM tasks", one=True)['count']
    done_tasks = query_db("SELECT COUNT(*) as count FROM tasks WHERE done=1", one=True)['count']
    progress = int((done_tasks/total_tasks)*100) if total_tasks else 0

    return render_template('index.html', tasks=tasks, progress=progress)

@app.route('/add', methods=['POST'])
def add():
    content = request.form.get('content')
    priority = request.form.get('priority') or 'Medium'
    tag = request.form.get('tag') or ''
    due_date = request.form.get('due_date') or None
    if content:
        query_db("INSERT INTO tasks (content, priority, tag, due_date) VALUES (?, ?, ?, ?)",
                 [content, priority, tag, due_date])
        flash("Task added!", "success")
    return redirect(url_for('index'))

@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit(task_id):
    task = query_db("SELECT * FROM tasks WHERE id=?", [task_id], one=True)
    if request.method == 'POST':
        new_content = request.form.get('content')
        priority = request.form.get('priority') or 'Medium'
        tag = request.form.get('tag') or ''
        due_date = request.form.get('due_date') or None
        query_db("UPDATE tasks SET content=?, priority=?, tag=?, due_date=? WHERE id=?",
                 [new_content, priority, tag, due_date, task_id])
        flash("Task updated!", "success")
        return redirect(url_for('index'))
    return render_template('edit.html', task=task)

@app.route('/delete/<int:task_id>', methods=['POST'])
def delete(task_id):
    task = query_db("SELECT * FROM tasks WHERE id=?", [task_id], one=True)
    query_db("INSERT INTO archive (content, done, priority, tag, due_date, created_at) VALUES (?, ?, ?, ?, ?, ?)",
             [task['content'], task['done'], task['priority'], task['tag'], task['due_date'], task['created_at']])
    query_db("DELETE FROM tasks WHERE id=?", [task_id])
    flash("Task archived!", "success")
    return redirect(url_for('index'))

@app.route('/toggle/<int:task_id>', methods=['POST'])
def toggle(task_id):
    task = query_db("SELECT done FROM tasks WHERE id=?", [task_id], one=True)
    if task:
        done = 0 if task['done'] else 1
        query_db("UPDATE tasks SET done=? WHERE id=?", [done, task_id])
        flash("Task status updated!", "success")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)

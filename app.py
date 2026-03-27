from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute('''
                   CREATE TABLE IF NOT EXISTS tasks (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   title TEXT NOT NULL,
                   status TEXT NOT NULL DEFAULT 'To Do'
                   )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index(): # открывает базу и передает информацию в HTML-шаблон
    current_filter = request.args.get('filter', 'all')
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks WHERE status = 'To Do'")
    todo_tasks = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks WHERE status = 'Done'")
    done_tasks = cursor.fetchone()[0]

    if current_filter == 'todo':
        cursor.execute("SELECT id, title, status FROM tasks WHERE status = 'To Do' ORDER BY id DESC")
    elif current_filter == 'done':
        cursor.execute("SELECT id, title, status FROM tasks WHERE status = 'Done' ORDER BY id DESC")
    else:
        cursor.execute("SELECT id, title, status FROM tasks ORDER BY id DESC")
    tasks = cursor.fetchall()
    conn.close()
    return render_template(
        'index.html',
        tasks=tasks,
        current_filter=current_filter,
        total_tasks=total_tasks,
        todo_tasks=todo_tasks,
        done_tasks=done_tasks
    )

@app.route('/add', methods=['POST'])
def add():
    title = request.form.get('title', '').strip() # берет текст из формы, убирает пробелы
    if title: # если строка ввода не пустая, то сохраняет в базу
        conn = sqlite3.connect('tasks.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO tasks (title) VALUES (?)', (title,))
        conn.commit() # сохраняет
        conn.close()  # закрывает
    return redirect(url_for('index'))

@app.route('/toggle/<int:task_id>')
def toggle(task_id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute('SELECT status FROM tasks WHERE id = ?', (task_id, ))
    task = cursor.fetchone()
    if task:
        new_status = 'Done' if task[0] == 'To Do' else 'To Do'
        cursor.execute('UPDATE tasks SET status = ? WHERE id = ?', (new_status, task_id))
        conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete/<int:task_id>')
def delete(task_id):
    conn = sqlite3.connect('tasks.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()  # создание базы при первом запуске
    app.run(debug=True) # запуск в режиме отладки
    
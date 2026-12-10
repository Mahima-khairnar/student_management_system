from flask import Flask
from flask import render_template
from flask import request, redirect, url_for
import sqlite3

app = Flask(__name__)
def create_table():
    conn = sqlite3.connect('students.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    Roll TEXT,
    course TEXT
        )
    ''')
    conn.commit()
    conn.close()
create_table()
@app.route('/')
def home():
    conn = sqlite3.connect('students.db')
    total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    total_courses = conn.execute("SELECT COUNT(DISTINCT course) FROM students").fetchone()[0]
    recent_students = conn.execute("SELECT * FROM students ORDER BY id DESC LIMIT 5").fetchall()
    conn.close()
    return render_template('index.html', 
    total_students=total_students,
    total_courses=total_courses,
    recent_students=recent_students
    )
@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll']
        course = request.form['course']
        conn = sqlite3.connect('students.db')
        existing = conn.execute("SELECT * FROM students WHERE Roll = ?", (roll,)).fetchone()
        if existing:
            conn.close()
            return render_template(
                'add.html',
                duplicate=1,
                name=name,
                course=course
            )
        conn.execute("INSERT INTO students(name, Roll, course) VALUES(?, ?, ?)",(name, roll, course))
        conn.commit()
        conn.close()
        return redirect('/students?added=1')
    return render_template('add.html')
@app.route('/students')
def view_students():
    conn = sqlite3.connect('students.db')
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template('students.html',students=students)
@app.route('/delete/<int:id>')
def delete_student(id):
    conn = sqlite3.connect('students.db')
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/students?deleted=1')
@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update_student(id):
    conn = sqlite3.connect('students.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll']
        course = request.form['course']
        existing = cursor.execute("SELECT * FROM students WHERE Roll=? AND  id!=?" , (roll, id)).fetchone()
        if existing:
            conn.close()
            return render_template(
                'update.html',
                student=(id, name, roll, course),
                error="Roll Number already exists!"
            )
        cursor.execute("UPDATE students SET name=?, Roll=?, course=? WHERE id=?", (name, roll, course,id))
        conn.commit()
        conn.close()
        return redirect('/students?updated=1')
    student = cursor.execute("SELECT * FROM students WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template('update.html', student=student)
@app.route('/search', methods=['GET' , 'POST'])
def search_student():
    students = []
    keyword = ''
    if request.method == 'POST':
        keyword = request.form['keyword']
        conn = sqlite3.connect('students.db')
        students = conn.execute("SELECT * FROM students WHERE name LIKE ? OR Roll LIKE ?" , ('%' + keyword + '%' , '%' + keyword + '%')).fetchall()
        conn.close()
    return render_template('search.html', students=students, keyword=keyword)    
if __name__ == '__main__':
    app.run(debug=True,
    use_reloader=False)
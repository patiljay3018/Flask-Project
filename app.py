from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# Create Database and Tables
def init_db():
    conn = sqlite3.connect('students.db')
    conn.execute('CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, age INTEGER)')
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, password TEXT)')
    conn.close()

init_db()

# Create default user (admin)
def create_user():
    conn = sqlite3.connect('students.db')
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username='admin'")
    if not cur.fetchone():
        conn.execute("INSERT INTO users (username,password) VALUES ('admin','admin')")
    conn.commit()
    conn.close()

create_user()

# Login Page
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('students.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
        user = cur.fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect('/')
        else:
            return "Invalid Login"

    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# Home Page
@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('students.db')
    cur = conn.cursor()
    cur.execute("SELECT * FROM students")
    data = cur.fetchall()
    conn.close()
    return render_template('index.html', students=data)

# Add Student
@app.route('/add', methods=['GET','POST'])
def add():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        conn = sqlite3.connect('students.db')
        conn.execute("INSERT INTO students (name, age) VALUES (?,?)",(name,age))
        conn.commit()
        conn.close()
        return redirect('/')
    return render_template('add.html')

# Delete Student
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('students.db')
    conn.execute("DELETE FROM students WHERE id=?",(id,))
    conn.commit()
    conn.close()
    return redirect('/')

# Update Student
@app.route('/update/<int:id>', methods=['GET','POST'])
def update(id):
    conn = sqlite3.connect('students.db')
    cur = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        conn.execute("UPDATE students SET name=?, age=? WHERE id=?",(name,age,id))
        conn.commit()
        conn.close()
        return redirect('/')

    cur.execute("SELECT * FROM students WHERE id=?", (id,))
    data = cur.fetchone()
    conn.close()
    return render_template('update.html', student=data)

# Run App
if __name__ == '__main__':
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import qrcode
import uuid
import os

app = Flask(__name__)

# ================= DATABASE =================

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            password TEXT,
            role TEXT
        )
    ''')
    

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            date TEXT,
            location TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id TEXT PRIMARY KEY,
            event_id INTEGER,
            user_email TEXT,
            is_used INTEGER DEFAULT 0
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# ================= HOME =================

@app.route('/')
def home():
    return render_template('index.html')

# ================= REGISTER =================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (name, email, password, role)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('home'))

    return render_template('register.html')

# ================= CREATE EVENT =================

@app.route('/create_event', methods=['GET', 'POST'])
def create_event():
    if request.method == 'POST':
        title = request.form['title']
        date = request.form['date']
        location = request.form['location']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO events (title, date, location) VALUES (?, ?, ?)",
            (title, date, location)
        )
        conn.commit()
        conn.close()

        return redirect(url_for('events'))

    return render_template('create_event.html')

# ================= VIEW EVENTS =================

@app.route('/events')
def events():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM events")
    events = cursor.fetchall()
    conn.close()

    return render_template('events.html', events=events)

# ================= BOOK TICKET =================

@app.route('/book/<int:event_id>', methods=['POST'])
def book_ticket(event_id):
    email = request.form['email']
    ticket_id = str(uuid.uuid4())

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tickets (id, event_id, user_email) VALUES (?, ?, ?)",
        (ticket_id, event_id, email)
    )
    conn.commit()
    conn.close()

    if not os.path.exists("static/qr_codes"):
        os.makedirs("static/qr_codes")

    img = qrcode.make(ticket_id)
    qr_path = f"static/qr_codes/{ticket_id}.png"
    img.save(qr_path)

    return f"""
    <h2>Ticket Booked Successfully 🎉</h2>
    <p>Ticket ID: {ticket_id}</p>
    <img src="/static/qr_codes/{ticket_id}.png">
    <br><br>
    <a href="/">Go Home</a>
    """

# ================= SCAN =================

@app.route('/scan', methods=['GET', 'POST'])
def scan():
    if request.method == 'POST':
        ticket_id = request.form['ticket_id']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT is_used FROM tickets WHERE id=?", (ticket_id,))
        result = cursor.fetchone()

        if result:
            if result[0] == 0:
                cursor.execute("UPDATE tickets SET is_used=1 WHERE id=?", (ticket_id,))
                conn.commit()
                message = "Entry Allowed ✅"
            else:
                message = "Ticket Already Used ❌"
        else:
            message = "Invalid Ticket ❌"

        conn.close()
        return f"<h2>{message}</h2><a href='/'>Go Home</a>"

    return render_template('scan.html')

# ================= RUN =================

if __name__ == '__main__':
    app.run(debug=True)
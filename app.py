# ==========================
# app.py  (Main Flask App)
# ==========================

from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey" 
 # needed for flash messages

# ---------- DATABASE SETUP ----------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  email TEXT,
                  message TEXT,
                  date TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS visitors
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  ip TEXT,
                  date TIMESTAMP)''')
    conn.commit()
    conn.close()

init_db()

# ---------- ROUTES ----------
# Home (logs visitors)
@app.route("/")
def home():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("INSERT INTO visitors (ip, date) VALUES (?, ?)",
              (request.remote_addr, datetime.now()))
    conn.commit()
    conn.close()
    return render_template("home.html")

# About page
@app.route("/about")
def about():
    return render_template("about.html")

# Projects page
@app.route("/projects")
def projects():
    return render_template("projects.html")

# Contact page (form + messages)
@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        message = request.form["message"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO messages (name, email, message, date) VALUES (?, ?, ?, ?)",
                  (name, email, message, datetime.now()))
        conn.commit()
        conn.close()

        flash("✅ Your message has been sent successfully!")
        return redirect(url_for("contact"))
    return render_template("contact.html")

# Dashboard (admin only)
@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM messages ORDER BY date DESC")
    messages = c.fetchall()
    c.execute("SELECT * FROM visitors ORDER BY date DESC LIMIT 10")
    visitors = c.fetchall()
    conn.close()
    return render_template("dashboard.html", messages=messages, visitors=visitors)

# ---------- RUN APP ----------
if __name__ == "__main__":
    app.run(debug=True)
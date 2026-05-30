from flask import Flask, render_template, request, redirect, session, Response
import smtplib
from email.mime.text import MIMEText
from xhtml2pdf import pisa
import sqlite3
from io import BytesIO
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "your_secret_key"  # required for session

# ✅ Database helper functions
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, password TEXT)")
    conn.commit()
    conn.close()

def add_user(email, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    hashed_pw = generate_password_hash(password)
    c.execute("INSERT INTO users (email, password) VALUES (?, ?)", (email, hashed_pw))
    conn.commit()
    conn.close()

def check_user(email, password):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT password FROM users WHERE email=?", (email,))
    result = c.fetchone()
    conn.close()
    if result:
        return check_password_hash(result[0], password)
    return False

# ✅ Initialize DB
init_db()

# ✅ Home route
@app.route("/")
def home():
    return redirect("/login")

# ✅ Signup route
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        add_user(email, password)
        return redirect("/login")
    return render_template("signup.html")

# ✅ Login route
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        if check_user(email, password):
            session["user_email"] = email
            return redirect("/events")
        else:
            return "Invalid credentials"
    return render_template("login.html")

# ✅ Events page
@app.route("/events")
def events():
    if "user_email" not in session:
        return redirect("/login")
    return render_template("events.html")

# ✅ Wedding route
@app.route("/wedding")
def wedding():
    if "user_email" not in session:
        return redirect("/login")
    return render_template("wedding.html")

# ✅ Birthday route
@app.route("/birthday")
def birthday():
    if "user_email" not in session:
        return redirect("/login")
    return render_template("birthday.html")

# ✅ Party route
@app.route("/party")
def party():
    if "user_email" not in session:
        return redirect("/login")
    return render_template("party.html")

# ✅ Invite route
@app.route("/invite", methods=["POST"])
def invite():
    to_person = request.form["to_person"]
    event_for = request.form["event_for"]
    event_date = request.form["event_date"]
    event_time = request.form["event_time"]
    event_place = request.form["event_place"]
    rsvp_email = request.form["rsvp_email"]

    return render_template("invite.html",
                           to_person=to_person,
                           event_for=event_for,
                           event_date=event_date,
                           event_time=event_time,
                           event_place=event_place,
                           rsvp_email=rsvp_email)

# ✅ Send via Email
@app.route("/send_email", methods=["POST"])
def send_email():
    to_email = request.form["to_email"]
    subject = request.form["subject"]
    body = request.form["body"]
    send_invitation(to_email, subject, body)
    return "Invitation sent successfully!"

# ✅ Download as PDF
@app.route("/download_invite", methods=["POST"])
def download_invite():
    to_person = request.form["to_person"]
    event_for = request.form["event_for"]
    event_date = request.form["event_date"]
    event_time = request.form["event_time"]
    event_place = request.form["event_place"]
    rsvp_email = request.form["rsvp_email"]

    html = render_template("invite.html",
                           to_person=to_person,
                           event_for=event_for,
                           event_date=event_date,
                           event_time=event_time,
                           event_place=event_place,
                           rsvp_email=rsvp_email)

    pdf_stream = BytesIO()
    pisa.CreatePDF(html, dest=pdf_stream)
    pdf_stream.seek(0)
    return Response(pdf_stream, mimetype="application/pdf",
                    headers={"Content-Disposition": "attachment;filename=invitation.pdf"})

# ✅ Email sending helper
def send_invitation(to_email, subject, body):
    sender_email = "yourgmail@gmail.com"
    password = "your-app-password"  # use Gmail app password

    msg = MIMEText(body, "html")
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, password)
        server.sendmail(sender_email, to_email, msg.as_string())

# ✅ Logout route
@app.route("/logout")
def logout():
    session.pop("user_email", None)
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)

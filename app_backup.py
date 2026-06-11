from flask import Flask, render_template, request, redirect, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Database Configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# User Table
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

# Home Page
@app.route("/")
def home():
    return render_template("index.html")

# Signup Page
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        new_user = User(
            username=username,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")

    return render_template("signup.html")

# Login Page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(
            username=username,
            password=password
        ).first()

        if user:
            return redirect("/dashboard")

        return "Invalid Username or Password"

    return render_template("login.html")

# Dashboard + Upload
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if request.method == "POST":

        if "resume" in request.files:
            file = request.files["resume"]

            if file.filename != "":
                file.save(os.path.join(UPLOAD_FOLDER, file.filename))

    resumes = os.listdir(UPLOAD_FOLDER)

    return render_template(
        "dashboard.html",
        resumes=resumes
    )

# Open Uploaded Files
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )

# Profile
@app.route("/profile")
def profile():
    return render_template("profile.html")

# Create Database and Run App
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)
"""
app_stub.py — Startocode Student Portal (backend skeleton)
============================================================
Run this and the whole UI works immediately:

    pip install flask
    python app_stub.py
    # open http://127.0.0.1:5000

WHAT IS DONE FOR YOU
  • All six routes the templates expect, named per BACKEND_CONTRACT.md,
    so every page renders without errors.
  • The two async data endpoints that feed the State➜LGA dropdowns
    (/api/states and /api/lgas/<state>), built from the bundled
    static/data/states-lgas.json.

WHAT YOU IMPLEMENT  (search this file for "TODO")
  • A database (SQLite or MySQL) to store and read students.
  • Server-side validation of the submitted form.
  • Saving the uploaded image to static/uploads/ and its filename to the DB.
  • The search/filter query on the students list.
  • Persisting the status change in /update_status.

Until you add a database, the students list is empty and the table shows
"No student records yet." That is expected — wire in your DB and the data
appears.

Rename this file to app.py when you start (or keep both).
"""
import json
import os
import uuid

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from database import get_connection, init_db

init_db()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-fallback")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024   # 2 MB

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
DATA_FILE = os.path.join(BASE_DIR, "static", "data", "states-lgas.json")
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
ALLOWED_STATUSES = {"admitted", "undecided", "rejected"}


# ── Provided helper: read the bundled states + LGAs data ──────────────
def load_states_data():
    """Returns [{"state": "Abia State", "local": ["Aba North", ...]}, ...]."""
    with open(DATA_FILE, encoding="utf-8") as fh:
        return json.load(fh)


# ════════════════════════════════════════════════════════════════════
# Pages
# ════════════════════════════════════════════════════════════════════

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/portal")
def portal():
    return render_template("portal_form.html")


@app.route("/save_student", methods=["POST"])
def save_student():
    # The submitted fields are read here so you can see their names.
    student = {
        "firstname":  request.form.get("firstname", "").strip(),
        "middlename": request.form.get("middlename", "").strip(),
        "lastname":   request.form.get("lastname", "").strip(),
        "email":      request.form.get("email", "").strip(),
        "dob":        request.form.get("dob", "").strip(),
        "gender":     request.form.get("gender", "").strip(),
        "phone":      request.form.get("phone", "").strip(),
        "address":    request.form.get("address", "").strip(),
        "state":      request.form.get("state", "").strip(),
        "lga":        request.form.get("lga", "").strip(),
        "nextofkin":  request.form.get("nextofkin", "").strip(),
        "jamb":       request.form.get("jamb", "").strip(),
        "status":     "undecided",           # every new student starts undecided
        "image":      None,
    }
    image = request.files.get("image")

    missing_fields = [
        field for field in (
            "firstname", "lastname", "email", "dob", "gender",
            "phone", "address", "state", "lga", "nextofkin", "jamb",
        ) if not student[field]
    ]

    if missing_fields:
        error = "Please fill in all required fields."
        return render_template("portal_form.html", error=error, student=student)

    if "@" not in student["email"] or "." not in student["email"]:
        error = "Please provide a valid email address."
        return render_template("portal_form.html", error=error, student=student)

    try:
        student["jamb"] = int(student["jamb"])
    except ValueError:
        error = "JAMB score must be a number."
        return render_template("portal_form.html", error=error, student=student)

    if student["jamb"] < 0 or student["jamb"] > 400:
        error = "JAMB score must be between 0 and 400."
        return render_template("portal_form.html", error=error, student=student)

    if image and image.filename:
        original_filename = secure_filename(image.filename)
        if original_filename:
            filename = f"{uuid.uuid4().hex}_{original_filename}"
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            image.save(os.path.join(UPLOAD_FOLDER, filename))
            student["image"] = filename

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO students
            (firstname, middlename, lastname, email, dob, gender, phone,
             address, state, lga, nextofkin, jamb, image, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            student["firstname"], student["middlename"], student["lastname"],
            student["email"], student["dob"], student["gender"], student["phone"],
            student["address"], student["state"], student["lga"],
            student["nextofkin"], student["jamb"], student["image"],
            student["status"],
        ),
    )
    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("students"))


@app.route("/students")
def students():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip().lower()
    gender = request.args.get("gender", "").strip().lower()
    jamb = request.args.get("jamb", "").strip()

    query = ["SELECT * FROM students"]
    params = []
    filters = []

    if search:
        filters.append(
            "(firstname LIKE %s OR middlename LIKE %s OR lastname LIKE %s)"
        )
        like_search = f"%{search}%"
        params.extend([like_search, like_search, like_search])

    if status in ALLOWED_STATUSES:
        filters.append("status = %s")
        params.append(status)

    if gender in {"male", "female"}:
        filters.append("LOWER(gender) = %s")
        params.append(gender)

    if jamb:
        try:
            jamb_value = int(jamb)
            filters.append("jamb = %s")
            params.append(jamb_value)
        except ValueError:
            pass

    if filters:
        query.append("WHERE " + " AND ".join(filters))

    query.append("ORDER BY id DESC")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(" ".join(query), tuple(params))
    students = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template("students.html", students=students)


@app.route("/student/<int:id>")
def student_detail(id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE id = %s", (id,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()

    if student is None:
        abort(404)             # no such student yet
    return render_template("student_details.html", student=student)


@app.route("/update_status", methods=["POST"])
def update_status():
    # status.js sends JSON; this also accepts a normal form post.
    payload = request.get_json(silent=True) or request.form
    student_id = payload.get("student_id")
    new_status = payload.get("status")

    # Reject anything that isn't one of the three allowed values.
    if new_status not in ALLOWED_STATUSES:
        return jsonify(error=f"Invalid status '{new_status}'."), 400

    try:
        student_id = int(student_id)
    except (TypeError, ValueError):
        return jsonify(error="Invalid student ID."), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE students SET status = %s WHERE id = %s",
        (new_status, student_id),
    )
    conn.commit()
    updated = cursor.rowcount
    cursor.close()
    conn.close()

    if updated == 0:
        return jsonify(error="Student not found."), 404

    return jsonify(success=True, status=new_status)


# ════════════════════════════════════════════════════════════════════
# Async data endpoints (feed static/js/locations.js)
# Provided working so the form's dropdowns function once you write the
# fetch() calls. If you'd rather store states/LGAs in your own database,
# replace the bodies below with DB queries.
# ════════════════════════════════════════════════════════════════════

@app.route("/api/states")
def api_states():
    data = load_states_data()
    return jsonify([row["state"] for row in data])


@app.route("/api/lgas/<state>")
def api_lgas(state):
    for row in load_states_data():
        if row["state"] == state:
            return jsonify(row["local"])
    return jsonify([])          # unknown state → empty list


if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()                      # creates portal.db + table on first run
    app.run(debug=True)

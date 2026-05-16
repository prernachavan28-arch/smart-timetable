"""
Main Flask application for Smart Timetable Optimization System.
"""

import csv
import io
from functools import wraps

from flask import (
    Flask,
    flash,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from database import execute_query, fetch_all, fetch_one, initialize_database
from optimizer import generate_optimized_timetable


app = Flask(__name__)
app.secret_key = "smart_timetable_secret_key"

# Simple hardcoded admin credentials for mini-project demo.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Ensure tables exist whenever the application starts.
initialize_database()


def login_required(route_function):
    """Decorator to protect routes that require admin login."""

    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "admin_logged_in" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        return route_function(*args, **kwargs)

    return wrapper


@app.route("/", methods=["GET", "POST"])
def login():
    """Display login page and process login form."""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            flash("Login successful.", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid credentials. Try admin/admin123.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Clear session and logout."""
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    """Dashboard with quick statistics."""
    counts = {
        "teachers": len(fetch_all("SELECT * FROM teachers")),
        "subjects": len(fetch_all("SELECT * FROM subjects")),
        "classrooms": len(fetch_all("SELECT * FROM classrooms")),
        "timeslots": len(fetch_all("SELECT * FROM timeslots")),
        "timetable_entries": len(fetch_all("SELECT * FROM timetable")),
    }
    return render_template("dashboard.html", counts=counts)


@app.route("/add-teacher", methods=["GET", "POST"])
@login_required
def add_teacher():
    """Add teacher details and list existing teachers."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        subject = request.form.get("subject", "").strip()
        year = request.form.get("year", "").strip()
        if name and subject and year:
            execute_query(
                "INSERT INTO teachers (name, subject, year) VALUES (?, ?, ?)",
                (name, subject, year),
            )
            flash("Teacher added successfully.", "success")
            return redirect(url_for("add_teacher"))
        flash("All fields are required.", "danger")

    teachers = fetch_all("SELECT * FROM teachers ORDER BY id DESC")
    return render_template("add_teacher.html", teachers=teachers)


@app.route("/edit-teacher/<int:teacher_id>", methods=["GET", "POST"])
@login_required
def edit_teacher(teacher_id):
    """Edit teacher details."""
    teacher = fetch_one("SELECT * FROM teachers WHERE id = ?", (teacher_id,))
    if not teacher:
        flash("Teacher not found.", "danger")
        return redirect(url_for("add_teacher"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        subject = request.form.get("subject", "").strip()
        year = request.form.get("year", "").strip()
        if name and subject and year:
            execute_query(
                "UPDATE teachers SET name = ?, subject = ?, year = ? WHERE id = ?",
                (name, subject, year, teacher_id),
            )
            flash("Teacher updated successfully.", "success")
            return redirect(url_for("add_teacher"))
        flash("All fields are required.", "danger")

    return render_template("edit_teacher.html", teacher=teacher)


@app.route("/delete-teacher/<int:teacher_id>", methods=["POST"])
@login_required
def delete_teacher(teacher_id):
    """Delete teacher by ID."""
    execute_query("DELETE FROM teachers WHERE id = ?", (teacher_id,))
    flash("Teacher deleted successfully.", "info")
    return redirect(url_for("add_teacher"))


@app.route("/add-subject", methods=["GET", "POST"])
@login_required
def add_subject():
    """Add subject details and list existing subjects."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        year = request.form.get("year", "").strip()
        subject_type = request.form.get("subject_type", "").strip()
        lectures_per_week = request.form.get("lectures_per_week", "").strip()
        if (
            name
            and year
            and subject_type
            and lectures_per_week.isdigit()
            and int(lectures_per_week) > 0
        ):
            try:
                execute_query(
                    """
                    INSERT INTO subjects (name, year, subject_type, lectures_per_week)
                    VALUES (?, ?, ?, ?)
                    """,
                    (name, year, subject_type, int(lectures_per_week)),
                )
                flash("Subject added successfully.", "success")
                return redirect(url_for("add_subject"))
            except Exception:
                flash("Same subject already exists for this year/type.", "danger")
        else:
            flash("Provide valid inputs.", "danger")

    subjects = fetch_all("SELECT * FROM subjects ORDER BY id DESC")
    return render_template("add_subject.html", subjects=subjects)


@app.route("/edit-subject/<int:subject_id>", methods=["GET", "POST"])
@login_required
def edit_subject(subject_id):
    """Edit subject details."""
    subject = fetch_one("SELECT * FROM subjects WHERE id = ?", (subject_id,))
    if not subject:
        flash("Subject not found.", "danger")
        return redirect(url_for("add_subject"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        year = request.form.get("year", "").strip()
        subject_type = request.form.get("subject_type", "").strip()
        lectures_per_week = request.form.get("lectures_per_week", "").strip()
        if not (
            name
            and year
            and subject_type
            and lectures_per_week.isdigit()
            and int(lectures_per_week) > 0
        ):
            flash("Provide valid inputs.", "danger")
            return render_template("edit_subject.html", subject=subject)
        try:
            execute_query(
                """
                UPDATE subjects
                SET name = ?, year = ?, subject_type = ?, lectures_per_week = ?
                WHERE id = ?
                """,
                (name, year, subject_type, int(lectures_per_week), subject_id),
            )
            flash("Subject updated successfully.", "success")
            return redirect(url_for("add_subject"))
        except Exception:
            flash("Same subject already exists for this year/type.", "danger")

    return render_template("edit_subject.html", subject=subject)


@app.route("/delete-subject/<int:subject_id>", methods=["POST"])
@login_required
def delete_subject(subject_id):
    """Delete subject by ID."""
    execute_query("DELETE FROM subjects WHERE id = ?", (subject_id,))
    flash("Subject deleted successfully.", "info")
    return redirect(url_for("add_subject"))


@app.route("/add-classroom", methods=["GET", "POST"])
@login_required
def add_classroom():
    """Add classroom details and list existing classrooms."""
    if request.method == "POST":
        room_no = request.form.get("room_no", "").strip()
        room_type = request.form.get("room_type", "").strip()
        if room_no and room_type:
            try:
                execute_query(
                    "INSERT INTO classrooms (room_no, room_type) VALUES (?, ?)",
                    (room_no, room_type),
                )
                flash("Classroom added successfully.", "success")
                return redirect(url_for("add_classroom"))
            except Exception:
                flash("Classroom already exists.", "danger")
        else:
            flash("Room number and type are required.", "danger")

    classrooms = fetch_all("SELECT * FROM classrooms ORDER BY id DESC")
    return render_template("add_classroom.html", classrooms=classrooms)


@app.route("/edit-classroom/<int:classroom_id>", methods=["GET", "POST"])
@login_required
def edit_classroom(classroom_id):
    """Edit classroom details."""
    classroom = fetch_one("SELECT * FROM classrooms WHERE id = ?", (classroom_id,))
    if not classroom:
        flash("Classroom not found.", "danger")
        return redirect(url_for("add_classroom"))

    if request.method == "POST":
        room_no = request.form.get("room_no", "").strip()
        room_type = request.form.get("room_type", "").strip()
        if not room_no or not room_type:
            flash("Room number and type are required.", "danger")
            return render_template("edit_classroom.html", classroom=classroom)
        try:
            execute_query(
                "UPDATE classrooms SET room_no = ?, room_type = ? WHERE id = ?",
                (room_no, room_type, classroom_id),
            )
            flash("Classroom updated successfully.", "success")
            return redirect(url_for("add_classroom"))
        except Exception:
            flash("Classroom already exists.", "danger")

    return render_template("edit_classroom.html", classroom=classroom)


@app.route("/delete-classroom/<int:classroom_id>", methods=["POST"])
@login_required
def delete_classroom(classroom_id):
    """Delete classroom by ID."""
    execute_query("DELETE FROM classrooms WHERE id = ?", (classroom_id,))
    flash("Classroom deleted successfully.", "info")
    return redirect(url_for("add_classroom"))


@app.route("/add-timeslot", methods=["GET", "POST"])
@login_required
def add_timeslot():
    """Add time slot details and list existing slots."""
    if request.method == "POST":
        day = request.form.get("day", "").strip()
        slot = request.form.get("slot", "").strip()
        if day and slot:
            execute_query("INSERT INTO timeslots (day, slot) VALUES (?, ?)", (day, slot))
            flash("Time slot added successfully.", "success")
            return redirect(url_for("add_timeslot"))
        flash("All fields are required.", "danger")

    timeslots = fetch_all("SELECT * FROM timeslots ORDER BY id DESC")
    return render_template("add_timeslot.html", timeslots=timeslots)


@app.route("/edit-timeslot/<int:timeslot_id>", methods=["GET", "POST"])
@login_required
def edit_timeslot(timeslot_id):
    """Edit timeslot details."""
    timeslot = fetch_one("SELECT * FROM timeslots WHERE id = ?", (timeslot_id,))
    if not timeslot:
        flash("Time slot not found.", "danger")
        return redirect(url_for("add_timeslot"))

    if request.method == "POST":
        day = request.form.get("day", "").strip()
        slot = request.form.get("slot", "").strip()
        if day and slot:
            execute_query(
                "UPDATE timeslots SET day = ?, slot = ? WHERE id = ?",
                (day, slot, timeslot_id),
            )
            flash("Time slot updated successfully.", "success")
            return redirect(url_for("add_timeslot"))
        flash("All fields are required.", "danger")

    return render_template("edit_timeslot.html", timeslot=timeslot)


@app.route("/delete-timeslot/<int:timeslot_id>", methods=["POST"])
@login_required
def delete_timeslot(timeslot_id):
    """Delete timeslot by ID."""
    execute_query("DELETE FROM timeslots WHERE id = ?", (timeslot_id,))
    flash("Time slot deleted successfully.", "info")
    return redirect(url_for("add_timeslot"))


@app.route("/generate-timetable", methods=["POST"])
@login_required
def generate_timetable():

    subjects = fetch_all("SELECT * FROM subjects")
    teachers = fetch_all("SELECT * FROM teachers")
    classrooms = fetch_all("SELECT * FROM classrooms")
    timeslots = fetch_all("SELECT * FROM timeslots")

    optimized_entries = generate_optimized_timetable(
        subjects=subjects,
        teachers=teachers,
        classrooms=classrooms,
        timeslots=timeslots,
    )

    if optimized_entries is None:
        flash(
            "Timetable generation failed. Check teachers, classrooms, and timeslots.",
            "danger",
        )
        return redirect(url_for("view_timetable"))

    execute_query("DELETE FROM timetable")

    for row in optimized_entries:

        execute_query(
            """
            INSERT INTO timetable
            (year, subject, subject_type, teacher, classroom, timeslot)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                row["year"],
                row["subject"],
                row["subject_type"],
                row["teacher"],
                row["classroom"],
                row["timeslot"],
            ),
        )

    flash("Timetable generated successfully!", "success")

    return redirect(url_for("view_timetable"))


@app.route("/timetable")
@login_required
def view_timetable():
    """View generated timetable records."""

    timetable_rows = fetch_all("""
    SELECT * FROM timetable
    ORDER BY
    CASE
        WHEN timeslot LIKE 'Monday%' THEN 1
        WHEN timeslot LIKE 'Tuesday%' THEN 2
        WHEN timeslot LIKE 'Wednesday%' THEN 3
        WHEN timeslot LIKE 'Thursday%' THEN 4
        WHEN timeslot LIKE 'Friday%' THEN 5
        WHEN timeslot LIKE 'Saturday%' THEN 6
    END,
    timeslot
    """)

    return render_template("timetable.html", timetable_rows=timetable_rows)

    


@app.route("/export-timetable-csv")
@login_required
def export_timetable_csv():
    """Export generated timetable as CSV file."""
    rows = fetch_all("SELECT * FROM timetable ORDER BY timeslot, year, subject_type, subject")
    if not rows:
        flash("No timetable data to export.", "warning")
        return redirect(url_for("view_timetable"))

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Year", "Subject", "Type", "Teacher", "Classroom", "Timeslot"])
    for row in rows:
        writer.writerow(
            [
                row["id"],
                row["year"],
                row["subject"],
                row["subject_type"],
                row["teacher"],
                row["classroom"],
                row["timeslot"],
            ]
        )

    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=timetable.csv"
    response.headers["Content-Type"] = "text/csv"
    return response


@app.route("/export-timetable-pdf")
@login_required
def export_timetable_pdf():
    """Export generated timetable as a simple PDF report."""
    rows = fetch_all("SELECT * FROM timetable ORDER BY timeslot, year, subject_type, subject")
    if not rows:
        flash("No timetable data to export.", "warning")
        return redirect(url_for("view_timetable"))

    pdf_buffer = io.BytesIO()
    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)
    width, height = A4
    y = height - 40

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, "Smart Timetable Optimization - Timetable Report")
    y -= 30

    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(40, y, "ID")
    pdf.drawString(70, y, "Year")
    pdf.drawString(115, y, "Subject")
    pdf.drawString(220, y, "Type")
    pdf.drawString(270, y, "Teacher")
    pdf.drawString(365, y, "Room")
    pdf.drawString(435, y, "Timeslot")
    y -= 18

    pdf.setFont("Helvetica", 9)
    for row in rows:
        if y < 40:
            pdf.showPage()
            y = height - 40
            pdf.setFont("Helvetica-Bold", 10)
            pdf.drawString(40, y, "ID")
            pdf.drawString(70, y, "Year")
            pdf.drawString(115, y, "Subject")
            pdf.drawString(220, y, "Type")
            pdf.drawString(270, y, "Teacher")
            pdf.drawString(365, y, "Room")
            pdf.drawString(435, y, "Timeslot")
            y -= 18
            pdf.setFont("Helvetica", 9)

        pdf.drawString(40, y, str(row["id"]))
        pdf.drawString(70, y, str(row["year"])[:6])
        pdf.drawString(115, y, row["subject"][:18])
        pdf.drawString(220, y, row["subject_type"][:8])
        pdf.drawString(270, y, row["teacher"][:14])
        pdf.drawString(365, y, row["classroom"][:10])
        pdf.drawString(435, y, row["timeslot"][:24])
        y -= 16

    pdf.save()
    pdf_buffer.seek(0)

    response = make_response(pdf_buffer.getvalue())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = "attachment; filename=timetable.pdf"
    return response


if __name__ == "__main__":
    app.run(debug=True)


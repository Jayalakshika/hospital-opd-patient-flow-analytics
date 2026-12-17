import csv
import io
from flask import Response, send_file
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from flask import Flask, render_template, jsonify, request
import mysql.connector

import os
from dotenv import load_dotenv

from flask import redirect, url_for, flash
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    current_user
)
from werkzeug.security import check_password_hash

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")

if not app.config["SECRET_KEY"] or not ADMIN_PASSWORD_HASH or not ADMIN_USERNAME:
    raise RuntimeError("Missing configuration in .env file")

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# ==================================
# ADMIN LOGIN SYSTEM
# ==================================

class AdminUser(UserMixin):
    def __init__(self):
        self.id = ADMIN_USERNAME


@login_manager.user_loader
def load_user(user_id):
    if user_id == ADMIN_USERNAME:
        return AdminUser()
    return None


# Admin Login Page
@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("home"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if (
            username == ADMIN_USERNAME
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        ):
            login_user(AdminUser())
            return redirect(url_for("home"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")


# Admin Logout
@app.route("/logout", methods=["POST"])
def logout():

    if current_user.is_authenticated:
        logout_user()

    return redirect(url_for("login"))


# Protect all pages and APIs
@app.before_request
def require_login():

    if request.endpoint not in ("login", "static"):
        if not current_user.is_authenticated:
            return redirect(url_for("login"))


# Database Connection
def get_database_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "hospital_opd_analysis"),
        port=int(os.getenv("DB_PORT", "3307"))
    )


# Reusable Database Function
def fetch_all(query, params=None):
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(query, params or ())
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()


# Date Filter Helper
def get_date_filter():
    start_date = request.args.get("start_date") or None
    end_date = request.args.get("end_date") or None

    condition = ""
    params = []

    if start_date:
        condition += " AND Appointment_Date >= %s"
        params.append(start_date)

    if end_date:
        condition += " AND Appointment_Date <= %s"
        params.append(end_date)

    return condition, params


# Dashboard Page
@app.route("/")
def home():
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM opd_appointments")
        total_visits = cursor.fetchone()[0]

        cursor.execute("""
            SELECT Department, COUNT(*) AS total
            FROM opd_appointments
            GROUP BY Department
            ORDER BY total DESC
            LIMIT 1
        """)
        top_department = cursor.fetchone()[0]

        cursor.execute("""
            SELECT Department, ROUND(AVG(Waiting_Time_Min), 2)
            FROM opd_appointments
            GROUP BY Department
            ORDER BY AVG(Waiting_Time_Min) DESC
            LIMIT 1
        """)
        waiting_result = cursor.fetchone()
        highest_waiting = waiting_result[1]
        waiting_department = waiting_result[0]

        cursor.execute("""
            SELECT HOUR(Arrival_Time), COUNT(*)
            FROM opd_appointments
            GROUP BY HOUR(Arrival_Time)
            ORDER BY COUNT(*) DESC
            LIMIT 1
        """)
        peak_hour = cursor.fetchone()[0]
        peak_arrival = f"{peak_hour:02d}:00"

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "index.html",
        total_visits=total_visits,
        top_department=top_department,
        highest_waiting=highest_waiting,
        waiting_department=waiting_department,
        peak_arrival=peak_arrival
    )


# Patient Flow Page
@app.route("/patient-flow")
def patient_flow():
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM opd_appointments")
        total_visits = cursor.fetchone()[0]

        cursor.execute("""
            SELECT HOUR(Arrival_Time), COUNT(*)
            FROM opd_appointments
            GROUP BY HOUR(Arrival_Time)
            ORDER BY COUNT(*) DESC
            LIMIT 1
        """)
        peak_hour = cursor.fetchone()[0]
        peak_arrival = f"{peak_hour:02d}:00"

        cursor.execute("""
            SELECT AVG(Waiting_Time_Min)
            FROM opd_appointments
        """)
        average_waiting = round(cursor.fetchone()[0], 2)

        cursor.execute("""
            SELECT AVG(Consultation_Duration_Min)
            FROM opd_appointments
        """)
        average_consultation = round(cursor.fetchone()[0], 2)

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "patient_flow.html",
        total_visits=total_visits,
        peak_arrival=peak_arrival,
        average_waiting=average_waiting,
        average_consultation=average_consultation
    )


# Patient Flow Statistics API
@app.route("/api/patient-flow-summary")
def patient_flow_summary():

    condition, params = get_date_filter()

    # Total visits
    total = fetch_all("""
        SELECT COUNT(*)
        FROM opd_appointments
        WHERE 1=1
    """ + condition, params)

    # Peak arrival hour
    peak = fetch_all("""
        SELECT HOUR(Arrival_Time), COUNT(*)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY HOUR(Arrival_Time)
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """, params)

    # Average waiting time
    waiting = fetch_all("""
        SELECT ROUND(AVG(Waiting_Time_Min), 2)
        FROM opd_appointments
        WHERE 1=1
    """ + condition, params)

    # Average consultation duration
    consultation = fetch_all("""
        SELECT ROUND(AVG(Consultation_Duration_Min), 2)
        FROM opd_appointments
        WHERE 1=1
    """ + condition, params)

    return jsonify({
        "total_visits": total[0][0],
        "peak_arrival": f"{peak[0][0]:02d}:00" if peak else "No Data",
        "average_waiting": float(waiting[0][0]) if waiting[0][0] is not None else 0,
        "average_consultation": float(consultation[0][0]) if consultation[0][0] is not None else 0
    })


# Departments Page
@app.route("/departments")
def departments():
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT COUNT(DISTINCT Department)
            FROM opd_appointments
        """)
        total_departments = cursor.fetchone()[0]

        cursor.execute("""
            SELECT Department, COUNT(*) AS total
            FROM opd_appointments
            GROUP BY Department
            ORDER BY total DESC
            LIMIT 1
        """)
        top_result = cursor.fetchone()
        top_department = top_result[0]
        highest_visits = top_result[1]

        cursor.execute("""
            SELECT Department
            FROM opd_appointments
            GROUP BY Department
            ORDER BY AVG(Waiting_Time_Min) DESC
            LIMIT 1
        """)
        highest_waiting_department = cursor.fetchone()[0]

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "departments.html",
        total_departments=total_departments,
        top_department=top_department,
        highest_visits=highest_visits,
        highest_waiting_department=highest_waiting_department
    )


# Departments Statistics API
@app.route("/api/departments-summary")
def departments_summary():

    condition, params = get_date_filter()

    total = fetch_all("""
        SELECT COUNT(DISTINCT Department)
        FROM opd_appointments
        WHERE 1=1
    """ + condition, params)

    top = fetch_all("""
        SELECT Department, COUNT(*) AS total
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Department
        ORDER BY total DESC
        LIMIT 1
    """, params)

    waiting = fetch_all("""
        SELECT Department, ROUND(AVG(Waiting_Time_Min), 2)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Department
        ORDER BY AVG(Waiting_Time_Min) DESC
        LIMIT 1
    """, params)

    return jsonify({
        "total_departments": total[0][0],
        "top_department": top[0][0] if top else "No Data",
        "highest_visits": top[0][1] if top else 0,
        "highest_waiting_department": waiting[0][0] if waiting else "No Data"
    })


# Doctor Workload Page
@app.route("/doctor-workload")
def doctor_workload():
    connection = get_database_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                Doctor,
                COUNT(*) AS total_patients,
                ROUND(AVG(Waiting_Time_Min), 2) AS avg_waiting,
                ROUND(AVG(Consultation_Duration_Min), 2) AS avg_consultation
            FROM opd_appointments
            GROUP BY Doctor
            ORDER BY total_patients DESC
        """)

        doctor_data = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "doctor_workload.html",
        doctor_data=doctor_data
    )



# Doctor Workload Summary and Table API
@app.route("/api/doctor-workload-summary")
def doctor_workload_summary():

    condition, params = get_date_filter()

    # Overall statistics
    summary = fetch_all("""
        SELECT
            COUNT(DISTINCT Doctor),
            COUNT(*),
            ROUND(AVG(Waiting_Time_Min), 2)
        FROM opd_appointments
        WHERE 1=1
    """ + condition, params)

    # Doctor-wise performance with date filter
    doctors = fetch_all("""
        SELECT
            Doctor,
            COUNT(*) AS total_patients,
            ROUND(AVG(Waiting_Time_Min), 2),
            ROUND(AVG(Consultation_Duration_Min), 2)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Doctor
        ORDER BY total_patients DESC
    """, params)

    return jsonify({
        "total_doctors": summary[0][0],
        "total_patients": summary[0][1],
        "average_waiting": float(summary[0][2]) if summary[0][2] is not None else 0,
        "top_doctor": doctors[0][0] if doctors else "No Data",
        "doctors": [
            {
                "name": row[0],
                "total_patients": row[1],
                "average_waiting": float(row[2]) if row[2] is not None else 0,
                "average_consultation": float(row[3]) if row[3] is not None else 0
            }
            for row in doctors
        ]
    })


# Reports Page
@app.route("/reports")
def reports():
    return render_template("reports.html")


# ==============================
# CSV EXPORT
# ==============================

@app.route("/export/csv")
def export_csv():
    rows = fetch_all("""
        SELECT Patient_ID, Appointment_Date, Department, Doctor,
               Age, Gender, Appointment_Time, Arrival_Time,
               Consultation_Start, Consultation_End,
               Waiting_Time_Min, Consultation_Duration_Min, Status
        FROM opd_appointments
        ORDER BY Appointment_Date DESC
    """)

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Patient ID", "Appointment Date", "Department", "Doctor",
        "Age", "Gender", "Appointment Time", "Arrival Time",
        "Consultation Start", "Consultation End",
        "Waiting Time (Min)", "Consultation Duration (Min)", "Status"
    ])

    writer.writerows(rows)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=hospital_opd_data.csv"
        }
    )


# ==============================
# PDF EXPORT
# ==============================

@app.route("/export/pdf")
def export_pdf():
    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elements = []

    summary = fetch_all("""
        SELECT COUNT(*),
               COUNT(DISTINCT Department),
               ROUND(AVG(Waiting_Time_Min), 2),
               ROUND(AVG(Consultation_Duration_Min), 2)
        FROM opd_appointments
    """)

    department_data = fetch_all("""
        SELECT Department, COUNT(*) AS total_patients,
               ROUND(AVG(Waiting_Time_Min), 2)
        FROM opd_appointments
        GROUP BY Department
        ORDER BY total_patients DESC
    """)

    total, departments, avg_wait, avg_duration = summary[0]

    elements.append(Paragraph(
        "Hospital OPD Analytical Report", styles["Title"]
    ))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph(
        "Patient Flow and Resource Utilization Analysis",
        styles["Heading2"]
    ))
    elements.append(Spacer(1, 15))

    elements.append(Paragraph(
        "<b>Executive Summary</b>", styles["Heading2"]
    ))

    summary_data = [
        ["Metric", "Value"],
        ["Total Completed Appointments", str(total)],
        ["Total Departments", str(departments)],
        ["Average Waiting Time", f"{avg_wait} minutes"],
        ["Average Consultation Duration", f"{avg_duration} minutes"]
    ]

    summary_table = Table(summary_data, colWidths=[250, 200])
    summary_table.setStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B55")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ])

    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(
        "Department Performance", styles["Heading2"]
    ))
    elements.append(Spacer(1, 10))

    dept_table_data = [
        ["Department", "Patient Visits", "Avg Waiting (Min)"]
    ]

    for row in department_data:
        dept_table_data.append([
            str(row[0]), str(row[1]), str(row[2])
        ])

    dept_table = Table(
        dept_table_data,
        colWidths=[180, 120, 150]
    )

    dept_table.setStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B55")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ])

    elements.append(dept_table)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(
        "Dataset Note", styles["Heading2"]
    ))
    elements.append(Paragraph(
        "This academic project uses synthetic hospital data. "
        "The database currently contains completed appointments only.",
        styles["BodyText"]
    ))

    doc.build(elements)
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="hospital_opd_report.pdf",
        mimetype="application/pdf"
    )

# ==========================================
# DATE-FILTERED DASHBOARD SUMMARY API
# ==========================================

@app.route("/api/dashboard-summary")
def dashboard_summary():

    condition, params = get_date_filter()

    total = fetch_all("""
        SELECT COUNT(*)
        FROM opd_appointments
        WHERE 1=1
    """ + condition, params)

    top = fetch_all("""
        SELECT Department, COUNT(*) AS total
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Department
        ORDER BY total DESC
        LIMIT 1
    """, params)

    waiting = fetch_all("""
        SELECT Department, ROUND(AVG(Waiting_Time_Min), 2)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Department
        ORDER BY AVG(Waiting_Time_Min) DESC
        LIMIT 1
    """, params)

    peak = fetch_all("""
        SELECT HOUR(Arrival_Time), COUNT(*)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY HOUR(Arrival_Time)
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """, params)

    return jsonify({
        "total_visits": total[0][0],
        "top_department": top[0][0] if top else "No Data",
        "highest_waiting": float(waiting[0][1]) if waiting and waiting[0][1] is not None else 0,
        "waiting_department": waiting[0][0] if waiting else "No Data",
        "peak_arrival": f"{peak[0][0]:02d}:00" if peak else "No Data"
    })


# ==========================================
# LIVE CHART API ROUTES WITH DATE FILTER
# ==========================================

# 1. Department-wise Patient Visits
@app.route("/api/department-visits")
def department_visits():

    condition, params = get_date_filter()

    results = fetch_all("""
        SELECT Department, COUNT(*) AS total
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Department
        ORDER BY total DESC
    """, params)

    return jsonify({
        "labels": [row[0] for row in results],
        "values": [row[1] for row in results]
    })


# 2. Daily Patient Flow
@app.route("/api/daily-patient-flow")
def daily_patient_flow():

    condition, params = get_date_filter()

    results = fetch_all("""
        SELECT
            DATE_FORMAT(Appointment_Date, '%Y-%m-%d'),
            COUNT(*)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Appointment_Date
        ORDER BY Appointment_Date
    """, params)

    return jsonify({
        "labels": [row[0] for row in results],
        "values": [row[1] for row in results]
    })


# 3. Peak OPD Hours
@app.route("/api/peak-opd-hours")
def peak_opd_hours():

    condition, params = get_date_filter()

    results = fetch_all("""
        SELECT HOUR(Arrival_Time), COUNT(*)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY HOUR(Arrival_Time)
        ORDER BY HOUR(Arrival_Time)
    """, params)

    return jsonify({
        "labels": [f"{row[0]:02d}:00" for row in results],
        "values": [row[1] for row in results]
    })


# 4. Department-wise Waiting Time
@app.route("/api/department-waiting-time")
def department_waiting_time():

    condition, params = get_date_filter()

    results = fetch_all("""
        SELECT Department, ROUND(AVG(Waiting_Time_Min), 2)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Department
        ORDER BY AVG(Waiting_Time_Min) DESC
    """, params)

    return jsonify({
        "labels": [row[0] for row in results],
        "values": [float(row[1]) for row in results]
    })


# 5. Doctor Workload
@app.route("/api/doctor-workload")
def doctor_workload_api():

    condition, params = get_date_filter()

    results = fetch_all("""
        SELECT Doctor, COUNT(*)
        FROM opd_appointments
        WHERE 1=1
    """ + condition + """
        GROUP BY Doctor
        ORDER BY COUNT(*) DESC
    """, params)

    return jsonify({
        "labels": [row[0] for row in results],
        "values": [row[1] for row in results]
    })


# Run Flask Application
if __name__ == "__main__":
    app.run(debug=True)

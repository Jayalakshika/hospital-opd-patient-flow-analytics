import pandas as pd
from pathlib import Path

# Load cleaned dataset
df = pd.read_csv("data/cleaned_hospital_opd_data.csv")

df["Appointment_Date"] = pd.to_datetime(df["Appointment_Date"])

# Completed appointments
completed = df[df["Status"] == "Completed"].copy()

# Department analysis
department_visits = completed["Department"].value_counts()
top_department = department_visits.idxmax()

# Doctor workload
doctor_workload = completed["Doctor"].value_counts()
top_doctor = doctor_workload.idxmax()

# Waiting time analysis
waiting_by_department = completed.groupby(
    "Department"
)["Waiting_Time_Min"].mean()

highest_wait_department = waiting_by_department.idxmax()

# Daily patient flow
daily_visits = completed.groupby("Appointment_Date").size()
busiest_date = daily_visits.idxmax()

# Peak arrival hour
arrival_time = pd.to_datetime(
    completed["Arrival_Time"],
    format="%H:%M",
    errors="coerce"
)

hourly_visits = arrival_time.dt.hour.value_counts()
peak_hour = hourly_visits.idxmax()

# Appointment status
status_percentage = df["Status"].value_counts(normalize=True) * 100

# Generate report
report = f"""
========================================
HOSPITAL OPD - EDA INSIGHTS REPORT
========================================

TOTAL APPOINTMENTS: {len(df)}

COMPLETED APPOINTMENTS: {len(completed)}

TOP DEPARTMENT: {top_department}

TOP DOCTOR BY PATIENT COUNT: {top_doctor}

HIGHEST AVERAGE WAITING TIME:
{highest_wait_department}
({waiting_by_department.max():.2f} minutes)

BUSIEST DATE: {busiest_date.date()}

PEAK PATIENT ARRIVAL HOUR: {peak_hour}:00

APPOINTMENT STATUS:
{status_percentage.round(2).to_string()}

========================================
REPORT GENERATED SUCCESSFULLY
========================================
"""

print(report)

# Save report
output_path = Path("reports/eda_insights.txt")
output_path.parent.mkdir(parents=True, exist_ok=True)

output_path.write_text(report, encoding="utf-8")

print("EDA insights report saved successfully!")
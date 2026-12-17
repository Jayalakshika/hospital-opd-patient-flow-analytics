
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load cleaned dataset
df = pd.read_csv("data/cleaned_hospital_opd_data.csv")

# Convert date column
df["Appointment_Date"] = pd.to_datetime(
    df["Appointment_Date"]
)

# Select completed appointments
completed = df[df["Status"] == "Completed"].copy()

print("HOSPITAL OPD - EXPLORATORY DATA ANALYSIS")

# 2. Total appointments
print("\nTotal Appointments:", len(df))

# 3. Completed patients
print("Completed Appointments:", len(completed))

# 4. Department-wise patient visits
print("\nDEPARTMENT-WISE PATIENT VISITS")
print(completed["Department"].value_counts())

# 5. Daily patient visits
print("\nDAILY PATIENT VISITS")
daily_visits = completed.groupby(
    "Appointment_Date"
).size()

print(daily_visits.head(10))

# 6. Average waiting time
average_waiting = completed["Waiting_Time_Min"].mean()

print("\nAVERAGE WAITING TIME:",
      round(average_waiting, 2), "minutes")

# 7. Average consultation duration
average_consultation = completed[
    "Consultation_Duration_Min"
].mean()

print("AVERAGE CONSULTATION DURATION:",
      round(average_consultation, 2), "minutes")

# 8. Doctor-wise workload
print("\nDOCTOR-WISE WORKLOAD")
print(completed["Doctor"].value_counts())

# 9. Appointment status percentage
print("\nAPPOINTMENT STATUS PERCENTAGE")
print(df["Status"].value_counts(normalize=True) * 100)

print("\nEDA BASIC ANALYSIS COMPLETED!")

# 10. Department-wise Patient Visits Chart

department_visits = completed["Department"].value_counts()

plt.figure(figsize=(10, 6))

sns.barplot(
    x=department_visits.index,
    y=department_visits.values
)

plt.title("Department-wise Patient Visits")
plt.xlabel("Department")
plt.ylabel("Number of Patients")
plt.xticks(rotation=30)

plt.tight_layout()

plt.savefig("outputs/department_visits.png")

plt.show()

print("Department chart saved successfully!")

# 11. Daily Patient Flow Analysis

daily_visits = completed.groupby(
    "Appointment_Date"
).size()

plt.figure(figsize=(12, 6))

plt.plot(
    daily_visits.index,
    daily_visits.values,
    marker="o"
)

plt.title("Daily OPD Patient Flow")
plt.xlabel("Appointment Date")
plt.ylabel("Number of Patients")

plt.xticks(rotation=45)
plt.grid(True)

plt.tight_layout()

plt.savefig("outputs/daily_patient_flow.png")

plt.show()

print("Daily patient flow chart saved successfully!")

# 12. Department-wise Average Waiting Time

waiting_by_department = completed.groupby(
    "Department"
)["Waiting_Time_Min"].mean().sort_values(ascending=False)

plt.figure(figsize=(10, 6))

sns.barplot(
    x=waiting_by_department.index,
    y=waiting_by_department.values
)

plt.title("Average Waiting Time by Department")
plt.xlabel("Department")
plt.ylabel("Average Waiting Time (Minutes)")
plt.xticks(rotation=30)

plt.tight_layout()

plt.savefig("outputs/department_waiting_time.png")

plt.show()

print("Department waiting time chart saved successfully!")

# 13. Appointment Status Distribution

status_counts = df["Status"].value_counts()

plt.figure(figsize=(8, 8))

plt.pie(
    status_counts.values,
    labels=status_counts.index,
    autopct="%1.1f%%",
    startangle=90
)

plt.title("OPD Appointment Status Distribution")

plt.tight_layout()

plt.savefig("outputs/appointment_status.png")

plt.show()

print("Appointment status chart saved successfully!")

# 14. Doctor-wise Workload Analysis

doctor_workload = completed["Doctor"].value_counts()

plt.figure(figsize=(10, 6))

sns.barplot(
    x=doctor_workload.values,
    y=doctor_workload.index
)

plt.title("Doctor-wise Patient Workload")
plt.xlabel("Number of Patients")
plt.ylabel("Doctor")

plt.tight_layout()

plt.savefig("outputs/doctor_workload.png")

plt.show()

print("Doctor workload chart saved successfully!")

# 15. Peak OPD Arrival Hours Analysis

completed["Arrival_Time"] = pd.to_datetime(
    completed["Arrival_Time"],
    format="%H:%M",
    errors="coerce"
)

completed["Arrival_Hour"] = completed["Arrival_Time"].dt.hour

hourly_visits = completed["Arrival_Hour"].value_counts().sort_index()

plt.figure(figsize=(10, 6))

sns.barplot(
    x=hourly_visits.index,
    y=hourly_visits.values
)

plt.title("Peak OPD Patient Arrival Hours")
plt.xlabel("Arrival Hour")
plt.ylabel("Number of Patients")

plt.tight_layout()

plt.savefig("outputs/peak_opd_hours.png")

plt.show()

print("Peak OPD hours chart saved successfully!")
print("\nHourly Patient Visits:")
print(hourly_visits)

# 16. Correlation Analysis

correlation_data = completed[
    [
        "Age",
        "Waiting_Time_Min",
        "Consultation_Duration_Min"
    ]
]

correlation_matrix = correlation_data.corr()

plt.figure(figsize=(8, 6))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title("Hospital OPD Correlation Heatmap")

plt.tight_layout()

plt.savefig("outputs/correlation_heatmap.png")

plt.show()

print("Correlation heatmap saved successfully!")
print(correlation_matrix)

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

# 1. Initialize random generator
np.random.seed(42)

# 2. Number of patient records
n = 5000

# 3. Hospital departments and doctors
departments = {
    "Cardiology": ["Dr. Arun", "Dr. Ravi"],
    "Neurology": ["Dr. Priya", "Dr. Meena"],
    "Orthopedics": ["Dr. Kumar", "Dr. Suresh"],
    "Dermatology": ["Dr. Divya", "Dr. Anitha"],
    "General Medicine": ["Dr. Raj", "Dr. Karthik"]
}

# 4. Generate patient records
records = []

start_date = pd.Timestamp.today().normalize() - pd.Timedelta(days=89)
dates = pd.date_range(start=start_date, periods=90)

for i in range(n):

    patient_id = f"P{i+1:05d}"

    appointment_date = np.random.choice(dates)

    department = np.random.choice(list(departments.keys()))

    doctor = np.random.choice(departments[department])

    hour = np.random.randint(8, 17)
    minute = np.random.choice([0, 15, 30, 45])

    appointment_datetime = (
        pd.Timestamp(appointment_date)
        + pd.Timedelta(hours=hour, minutes=minute)
    )

    age = np.random.randint(1, 90)

    gender = np.random.choice(["Male", "Female"])

    status = np.random.choice(
        ["Completed", "Cancelled", "No-Show"],
        p=[0.85, 0.10, 0.05]
    )

    # 5. Generate arrival and consultation details
    if status == "Completed":

        arrival_datetime = appointment_datetime + pd.Timedelta(
            minutes=np.random.randint(-15, 46)
        )

        waiting_time = np.random.randint(5, 61)

        consultation_start = (
            arrival_datetime + pd.Timedelta(minutes=waiting_time)
        )

        consultation_duration = np.random.randint(5, 41)

        consultation_end = (
            consultation_start
            + pd.Timedelta(minutes=consultation_duration)
        )

        arrival_time = arrival_datetime.strftime("%H:%M")
        consultation_start_time = consultation_start.strftime("%H:%M")
        consultation_end_time = consultation_end.strftime("%H:%M")

    else:
        arrival_time = None
        consultation_start_time = None
        consultation_end_time = None
        waiting_time = None
        consultation_duration = None

    records.append({
        "Patient_ID": patient_id,
        "Appointment_Date": appointment_datetime.strftime("%Y-%m-%d"),
        "Department": department,
        "Doctor": doctor,
        "Age": age,
        "Gender": gender,
        "Appointment_Time": appointment_datetime.strftime("%H:%M"),
        "Arrival_Time": arrival_time,
        "Consultation_Start": consultation_start_time,
        "Consultation_End": consultation_end_time,
        "Waiting_Time_Min": waiting_time,
        "Consultation_Duration_Min": consultation_duration,
        "Status": status
    })

# 6. Convert records into a DataFrame
df = pd.DataFrame(records)

# 7. Save dataset as CSV
project_folder = Path(__file__).resolve().parents[1]
output_path = project_folder / "data" / "hospital_opd_data.csv"

df.to_csv(output_path, index=False)

# 8. Display dataset information
print("Hospital OPD Dataset Created Successfully!")
print("Total Records:", len(df))
print("\nFirst 5 Records:")
print(df.head())

print("\nDataset Shape:", df.shape)
print("\nDataset Columns:")
print(df.columns.tolist())

print("\nAppointment Status:")
print(df["Status"].value_counts())

print("\nSaved Location:", output_path)

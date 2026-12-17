
import os
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# Load cleaned hospital dataset
df = pd.read_csv("data/cleaned_hospital_opd_data.csv")

# Connect to MySQL Server
connection = mysql.connector.connect(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME", "hospital_opd_analysis"),
    port=int(os.getenv("DB_PORT", "3307"))
)

cursor = connection.cursor()

# Prepare SQL query
query = """
INSERT INTO opd_appointments (
    Patient_ID, Appointment_Date, Department, Doctor,
    Age, Gender, Appointment_Time, Arrival_Time,
    Consultation_Start, Consultation_End,
    Waiting_Time_Min, Consultation_Duration_Min, Status
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# Convert CSV rows into MySQL-compatible values
records = []

for _, row in df.iterrows():
    records.append((
        row["Patient_ID"],
        pd.to_datetime(row["Appointment_Date"]).date(),
        row["Department"],
        row["Doctor"],
        int(row["Age"]),
        row["Gender"],
        None if pd.isna(row["Appointment_Time"]) else str(row["Appointment_Time"]),
        None if pd.isna(row["Arrival_Time"]) else str(row["Arrival_Time"]),
        None if pd.isna(row["Consultation_Start"]) else str(row["Consultation_Start"]),
        None if pd.isna(row["Consultation_End"]) else str(row["Consultation_End"]),
        None if pd.isna(row["Waiting_Time_Min"]) else int(row["Waiting_Time_Min"]),
        None if pd.isna(row["Consultation_Duration_Min"]) else int(row["Consultation_Duration_Min"]),
        row["Status"]
    ))

# Insert records
cursor.executemany(query, records)
connection.commit()

print("Total records imported:", cursor.rowcount)
print("Hospital OPD data imported successfully!")

cursor.close()
connection.close()

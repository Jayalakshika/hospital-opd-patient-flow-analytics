
import pandas as pd

# Read hospital dataset
df = pd.read_csv("data/hospital_opd_data.csv")

# Display first 5 records
print("FIRST 5 RECORDS")
print(df.head())

# Dataset information
print("\nDATASET INFORMATION")
print(df.info())

# Dataset shape
print("\nDATASET SHAPE")
print(df.shape)

# Check missing values
print("\nMISSING VALUES")
print(df.isnull().sum())

# Check duplicate records
print("\nDUPLICATE RECORDS")
print(df.duplicated().sum())

# Check unique appointment statuses
print("\nAPPOINTMENT STATUS")
print(df["Status"].value_counts())


# Convert Appointment_Date into datetime
df["Appointment_Date"] = pd.to_datetime(
    df["Appointment_Date"],
    errors="coerce"
)

# Check updated data types
print("\nUPDATED DATA TYPES")
print(df.dtypes)

# Check invalid dates
print("\nINVALID DATES:")
print(df["Appointment_Date"].isnull().sum())


# Validate patient age
print("\nAGE VALIDATION")
print("Minimum Age:", df["Age"].min())
print("Maximum Age:", df["Age"].max())

# Validate department names
print("\nDEPARTMENTS")
print(df["Department"].unique())

# Validate appointment status
print("\nSTATUS VALIDATION")
print(df["Status"].unique())

# Check missing values for completed appointments
completed = df[df["Status"] == "Completed"]

print("\nCOMPLETED APPOINTMENT MISSING VALUES")
print(completed.isnull().sum())


# Save cleaned dataset
output_path = "data/cleaned_hospital_opd_data.csv"

df.to_csv(output_path, index=False)

print("\nCleaned dataset saved successfully!")

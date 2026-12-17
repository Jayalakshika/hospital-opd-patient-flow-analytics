
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

try:
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "hospital_opd_analysis"),
        port=int(os.getenv("DB_PORT", "3307"))
    )

    cursor = connection.cursor()

    query = """
    SELECT
        Status,
        COUNT(*) AS Total
    FROM opd_appointments
    GROUP BY Status;
    """

    cursor.execute(query)
    results = cursor.fetchall()

    print("\nHOSPITAL OPD APPOINTMENT ANALYSIS")
    print("---------------------------------")

    for row in results:
        print(row[0], ":", row[1])

    cursor.close()
    connection.close()

except mysql.connector.Error as error:
    print("Database Error:", error)

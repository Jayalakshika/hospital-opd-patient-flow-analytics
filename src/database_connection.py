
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

    if connection.is_connected():
        print("MySQL Database Connected Successfully!")

    connection.close()

except mysql.connector.Error as error:
    print("Database Connection Error:", error)

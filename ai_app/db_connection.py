import mysql.connector
import os
from pathlib import Path
from dotenv import load_dotenv

# Locate the .env file explicitly
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


if __name__ == "__main__":

    print("Environment file found:", ENV_PATH.exists())
    print("Username:", os.getenv("DB_USER"))
    print("Database:", os.getenv("DB_NAME"))
    print("Password loaded:", bool(os.getenv("DB_PASSWORD")))

    try:
        connection = get_connection()

        print("Connected to RevenueIQ database successfully!")

        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")

        for table in cursor.fetchall():
            print(table[0])

        cursor.close()
        connection.close()

    except mysql.connector.Error as error:
        print("Connection failed:", error)
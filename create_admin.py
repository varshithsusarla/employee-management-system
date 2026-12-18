import mysql.connector
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash
from getpass import getpass
import os

load_dotenv()

username = input("Enter admin username: ").strip()
password = getpass("Enter admin password: ")
confirm_password = getpass("Confirm admin password: ")

if not username:
    print("Username cannot be empty.")
elif len(password) < 8:
    print("Password must contain at least 8 characters.")
elif password != confirm_password:
    print("Passwords do not match.")
else:
    password_hash = generate_password_hash(password)

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO admins (username, password_hash) VALUES (%s, %s)",
            (username, password_hash)
        )

        connection.commit()
        print("Admin account created successfully!")

    except mysql.connector.IntegrityError:
        connection.rollback()
        print("Username already exists!")

    finally:
        cursor.close()
        connection.close()
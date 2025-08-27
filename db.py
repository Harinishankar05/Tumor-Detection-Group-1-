import mysql.connector
import os

def get_db_connection():
    # update credentials if needed (use env vars for security in prod)
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "root"),  # <-- put your MySQL password
        database=os.getenv("DB_NAME", "tumorvision")
    )
    return conn

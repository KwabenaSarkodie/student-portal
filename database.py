import mysql.connector
# database.py
import os

DB_CONFIG = {
    "host": "localhost",
    "user": "portal_user",
    "password": os.environ.get("MYSQL_PASSWORD", ""),
    "database": "portal_db",
}

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "King@sark1234",   # whatever you set when installing MySQL
    "database": "portal_db",
}


def get_connection():
    """Open a MySQL connection."""
    return mysql.connector.connect(**DB_CONFIG)


def init_db():
    """Create the students table if it doesn't exist yet."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id         INT AUTO_INCREMENT PRIMARY KEY,
            firstname  VARCHAR(100) NOT NULL,
            middlename VARCHAR(100),
            lastname   VARCHAR(100) NOT NULL,
            email      VARCHAR(150) NOT NULL,
            dob        VARCHAR(20),
            gender     VARCHAR(20),
            phone      VARCHAR(30),
            address    VARCHAR(255),
            state      VARCHAR(100),
            lga        VARCHAR(100),
            nextofkin  VARCHAR(150),
            jamb       INT,
            image      VARCHAR(255),
            status     VARCHAR(20) DEFAULT 'undecided'
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
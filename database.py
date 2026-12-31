
import os
import mysql.connector

def create_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv("MYSQL_PASSWORD"),
            database="solar_energy_db"
        )
    except mysql.connector.Error as error:
        print("Database Error:", error)
        return None


def create_users_table():
    connection = create_connection()
    if connection is None:
        return

    cursor = connection.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                has_solar BOOLEAN DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("SHOW COLUMNS FROM solar_records LIKE 'user_id'")
        if cursor.fetchone() is None:
            cursor.execute("""
                ALTER TABLE solar_records
                ADD COLUMN user_id INT NULL
            """)

        connection.commit()
        print("Database Updated Successfully!")

    except mysql.connector.Error as error:
        print("Database Error:", error)
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_users_table()

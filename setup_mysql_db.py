import mysql.connector
from mysql.connector import Error

def create_database():
    """Create MySQL database if it doesn't exist"""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password=''  # Change if you have a password
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS case_tracking_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print("Database 'case_tracking_db' created successfully!")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"Error creating database: {e}")
        print("\nMake sure MySQL is running and credentials are correct.")

if __name__ == "__main__":
    create_database()

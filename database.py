# database.py
import mysql.connector
from mysql.connector import Error


def get_connection():
    try:
        connection = mysql.connector.connect(
            host="127.0.0.1",   # or "localhost"
            port=3306,
            user="root",        # change if needed
            password="Kishore@1406",  # your MySQL password
            database="query_management"
        )

        if connection.is_connected():
            return connection

    except Error as e:
        print("Error while connecting to MySQL:", e)
        raise Exception(
            "Database connection failed. Please check credentials or MySQL server status."
        )
    
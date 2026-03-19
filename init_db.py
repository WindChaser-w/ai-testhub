import pymysql
from app.core.config import settings
from app.core.database import engine, Base
import os

def init_db():
    print("Connecting to MySQL to check/create database...")
    # Connect without database to create it
    connection = pymysql.connect(
        host=settings.MYSQL_HOST,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        port=settings.MYSQL_PORT
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {settings.MYSQL_DATABASE} CHARACTER SET utf8mb4")
        connection.commit()
        print(f"Database '{settings.MYSQL_DATABASE}' is ready.")
    finally:
        connection.close()

    print("Initializing tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")

    # Create upload and export directories
    dirs = ['./uploads', './exports']
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"Created directory: {d}")

if __name__ == "__main__":
    init_db()

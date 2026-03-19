from dotenv import load_dotenv
import os
from app.core.config import settings

load_dotenv()
print(f"MYSQL_USER: {os.getenv('MYSQL_USER')}")
print(f"MYSQL_PASSWORD: {os.getenv('MYSQL_PASSWORD')}")
print(f"Settings.MYSQL_PASSWORD: {settings.MYSQL_PASSWORD}")
print(f"DATABASE_URL: {settings.DATABASE_URL}")

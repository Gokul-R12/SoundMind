import os
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/soundmind_db")
SECRET_KEY = os.getenv("SECRET_KEY", "fallback-secret-key-change-this")

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@123")

print("YOUTUBE_API_KEY:", YOUTUBE_API_KEY[:8] if YOUTUBE_API_KEY else "NOT FOUND")
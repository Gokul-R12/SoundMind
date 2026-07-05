from pymongo import MongoClient
from config import MONGO_URI

# Create MongoDB client
client = MongoClient(MONGO_URI)

# Explicit DB name (important for Django stability)
db = client.get_database("soundmind_db")

# Collections
users_col = db["users"]
recent_songs_col = db["recent_songs"]
favorites_col = db["favorites"]
chat_history_col = db["chat_history"]

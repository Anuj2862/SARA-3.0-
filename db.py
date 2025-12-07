from pymongo import MongoClient
from datetime import datetime

# Replace with your MongoDB connection string
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "sara_db"
COLLECTION_NAME = "interactions"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

def log_interaction(user_text, emotion, bot_response):
    doc = {
        "timestamp": datetime.utcnow(),
        "user_text": user_text,
        "detected_emotion": emotion,
        "bot_response": bot_response
    }
    collection.insert_one(doc)

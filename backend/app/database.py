from pymongo import MongoClient

from app.config import settings

client = MongoClient(settings.MONGODB_URI)
db = client.get_database(settings.DATABASE_NAME)
deals_collection = db.get_collection("deals")


def test_connection():
    try:
        client.admin.command("ping")
        print("Pinged your deployment. You successfully connected to MongoDB!")
    except Exception as e:
        print(e)

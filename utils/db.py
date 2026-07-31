from pymongo import MongoClient
from config import Config

_client = None
_db = None

def get_db():
    global _client, _db
    if _db is None:
        _client = MongoClient(Config.MONGO_URI)
        _db = _client.get_database()
        if "rent_tracker" in Config.MONGO_URI and "localhost" in Config.MONGO_URI:
            _db = _client["rent_tracker"]
    return _db

def get_collection(name):
    return get_db()[name]


def ensure_indexes():
    """Create indexes needed for the app. Safe to call every startup."""
    get_collection("users").create_index("email", unique=True)

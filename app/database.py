
from pymongo import MongoClient
from app.config import MONGODB_URI

client = MongoClient(MONGODB_URI)

db = client["mydb"]

contracts_collection = db["contracts"]
analysis_collection = db["analysis"]
users_collection = db["users"]
chats_collection = db["chats"]


def init_db():
    # User indexes
    users_collection.create_index("email", unique=True)

    # Contract indexes
    contracts_collection.create_index("filename")
    contracts_collection.create_index("user_id")

    # Analysis indexes
    analysis_collection.create_index("contract_id")

    # Chat indexes
    chats_collection.create_index("user_id")
    chats_collection.create_index("contract_id")

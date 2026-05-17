from astrapy import DataAPIClient
import os
from dotenv import load_dotenv
from time import sleep


load_dotenv()

db_token= os.getenv("DB_TOKEN")



# Initialize the client
client = DataAPIClient()
db = client.get_database(
  os.getenv("DB_ENDPOINT"),
  token=db_token
)


def get_or_create_collection(db, collection_name):
    try:
        return db.create_collection(collection_name)
    except Exception as e:
        return db.get_collection(collection_name)

user = get_or_create_collection(db, "users")
product = get_or_create_collection(db, "products")
orders = get_or_create_collection(db, "orders")



print(f"Connected to Astra DB: {db.list_collection_names()}")


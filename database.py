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


user=db.create_collection("users")
product=db.create_collection("products")
orders=db.create_collection("orders")




print(f"Connected to Astra DB: {db.list_collection_names()}")


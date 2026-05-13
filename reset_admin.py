import sys
import os

# Add the current directory to sys.path so we can import from database and utills
sys.path.append(os.getcwd())

from database import user
from utills import hash_password
from dotenv import load_dotenv

load_dotenv()

email = os.getenv("ADMIN_EMAIL")
password = os.getenv("ADMIN_PASSWORD")

hashed = hash_password(password)


# Check if user exists
existing_user = user.find_one({"email": email})

if existing_user:
    print(f"User {email} found. Updating password...")
    user.update_one({"email": email}, {"$set": {"password": hashed}})
    print("Password updated successfully!")
else:
    print(f"User {email} not found. Creating user...")
    user.insert_one({
        "username": "Admin",
        "email": email,
        "password": hashed,
        "addresses": []
    })
    print("Admin user created successfully!")

print(f"Login with: \nEmail: {email}\nPassword: {password}")

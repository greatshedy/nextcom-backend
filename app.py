import os
from fastapi import FastAPI
from database import user,product, orders
from fastapi.middleware.cors import CORSMiddleware
from routes import allusers, admin, orders as orders_routes


app=FastAPI()

# Update this list with your production domains
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,            # List of allowed origins
    allow_credentials=True,           # Allow cookies/auth headers
    allow_methods=["*"],              # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],              # Allow all request headers
)



app.include_router(allusers.router)
app.include_router(orders_routes.router)
app.include_router(admin.router)




import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import user, product, orders, db
from fastapi.middleware.cors import CORSMiddleware
from routes import allusers, admin, orders as orders_routes


async def ping_services():
    while True:
        try:
            # Ping the database to keep it awake
            db.list_collection_names()
            print("Internal ping: Database kept alive.")
        except Exception as e:
            print("Internal ping failed:", e)
        # Sleep for 10 minutes (600 seconds)
        await asyncio.sleep(600)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the background task when the app starts
    task = asyncio.create_task(ping_services())
    yield
    # Clean up when the app shuts down
    task.cancel()

app = FastAPI(lifespan=lifespan)

# Update this list with your production domains
raw_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
origins = [origin.strip().rstrip('/') for origin in raw_origins if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,            # List of allowed origins
    allow_credentials=True,           # Allow cookies/auth headers
    allow_methods=["*"],              # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],              # Allow all request headers
)

@app.get("/keep-alive")
async def keep_alive():
    try:
        # A lightweight database call to keep Astra DB awake
        db.list_collection_names()
        return {"status": "alive", "message": "Backend and Database are active"}
    except Exception as e:
        return {"status": "error", "message": str(e)}



app.include_router(allusers.router)
app.include_router(orders_routes.router)
app.include_router(admin.router)




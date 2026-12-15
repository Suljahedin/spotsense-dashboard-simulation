from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, init_db
from app.routers import spots


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(engine)
    yield


app = FastAPI(
    title="SpotSense API",
    description=(
        "Simulated backend for the SpotSense parking dashboard. "
        "There are no real sensors: spot statuses are stored in SQLite "
        "and can be randomly changed via the simulation endpoint."
    ),
    version="0.1.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "spots", "description": "Parking spots and sensor simulation."},
    ],
)

# Allow the Vite dev server to call the API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(spots.router)

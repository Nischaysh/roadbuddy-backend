from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database.mongo import startup_db, shutdown_db
from .core.config import settings
from .features.auth.router import router as auth_router
from .features.users.router import router as users_router
from .features.helpers.router import router as helpers_router
from .features.requests.router import router as requests_router
from .features.chat.router import router as chat_router
from .features.locations.router import router as location_router
from .features.notifications.router import router as notifications_router
from .features.ratings.router import router as ratings_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup_db()
    yield
    await shutdown_db()


app = FastAPI(
    title="RoadBuddy API",
    description="Backend API for RoadBuddy & HelperBuddy roadside assistance platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(helpers_router)
app.include_router(requests_router)
app.include_router(chat_router)
app.include_router(location_router)
app.include_router(notifications_router)
app.include_router(ratings_router)


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "RoadBuddy API is running 🚗"}


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}

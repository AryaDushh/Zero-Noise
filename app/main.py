from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .routers import jobs, health, admin
from .database import engine
from sqlalchemy import text
from apscheduler.triggers.cron import CronTrigger
from .services.aggregator import run_full_aggregation
from apscheduler.schedulers.asyncio import AsyncIOScheduler

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start scheduler
    scheduler = AsyncIOScheduler()
    # Schedule aggregation every 12 hours (as per spec)
    scheduler.add_job(
        run_full_aggregation,
        trigger=CronTrigger(hour=settings.CRON_HOUR, timezone="UTC"),
        id="aggregation_job",
        max_instances=1,
        misfire_grace_time=600
    )
    scheduler.start()
    app.state.scheduler = scheduler
    yield
    # Shutdown: Stop scheduler
    scheduler.shutdown()

app = FastAPI(
    title="Zero-Noise Job Aggregator API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(admin.router, prefix="/admin", tags=["Admin"])

@app.get("/")
async def root():
    return {"message": "Welcome to Zero-Noise Job Aggregator API"}

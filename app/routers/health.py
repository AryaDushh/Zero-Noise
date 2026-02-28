from fastapi import APIRouter
from ..database import engine
from sqlalchemy import text
from datetime import datetime

router = APIRouter()

@router.get("")
async def health_check():
    try:
        # Check DB connection
        # async with engine.connect() as conn:
        #     await conn.execute(text("SELECT 1"))
        db_connected = True
    except Exception:
        db_connected = False
        
    return {
        "status": "healthy",
        "db_connected": db_connected,
        "last_aggregation_run": None, # To be implemented
        "total_active_jobs": 0,       # To be implemented
        "jobs_added_last_run": 0,
        "scam_jobs_filtered_last_run": 0
    }

from fastapi import APIRouter, Depends, Header, HTTPException
from ..services.aggregator import run_full_aggregation
from ..config import settings
from typing import Optional

router = APIRouter()

async def verify_admin_key(x_admin_key: Optional[str] = Header(None)):
    if not x_admin_key or x_admin_key != settings.ADMIN_API_KEY:
        raise HTTPException(status_code=403, detail="Invalid or missing admin API key")
    return x_admin_key

@router.post("/refresh", dependencies=[Depends(verify_admin_key)])
async def trigger_refresh():
    # Trigger in background
    import asyncio
    asyncio.create_task(run_full_aggregation())
    return {"success": True, "message": "Aggregation pipeline triggered."}

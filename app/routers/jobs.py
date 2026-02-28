from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import List, Optional
import uuid
from datetime import datetime, timedelta

from ..database import get_session
from ..models.job import Job, Report, JobType, VerificationStatus
from ..schemas.job import JobListItem, JobDetail, JobListResponse, ReportCreate

router = APIRouter()

import httpx
from ..config import settings

@router.get("", response_model=JobListResponse)
async def get_jobs(
    q: Optional[str] = None,
    location: Optional[str] = None,
    job_type: Optional[JobType] = None,
    date_range: int = Query(7, ge=1, le=30),
    verification_status: str = Query("ats_verified,career_page_match"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_session)
):
    try:
        # Try Database first
        # Base query
        query = select(Job).where(Job.is_archived == False)
        
        # Date range
        since_date = datetime.utcnow() - timedelta(days=date_range)
        query = query.where(Job.date_posted >= since_date)
        
        # Verification status
        v_statuses = verification_status.split(",")
        query = query.where(Job.verification_status.in_(v_statuses))
        
        # Keyword search
        if q:
            search = f"%{q}%"
            query = query.where(or_(
                Job.job_title.ilike(search),
                Job.company_name.ilike(search),
                Job.description.ilike(search)
            ))
            
        # Location
        if location:
            query = query.where(Job.location.ilike(f"%{location}%"))
            
        # Job Type
        if job_type:
            query = query.where(Job.job_type == job_type)
            
        # Sorting
        query = query.order_by(Job.date_posted.desc())
        
        # Total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await db.scalar(count_query)
        
        # Pagination
        query = query.offset(offset).limit(limit)
        result = await db.execute(query)
        jobs = result.scalars().all()
        
        results = []
        for job in jobs:
            results.append(JobListItem.model_validate(job))
            
        return {
            "total": total or 0,
            "limit": limit,
            "offset": offset,
            "results": results
        }
    except Exception as db_err:
        print(f"DB Connection failed, falling back to REST: {db_err}")
        # REST FALLBACK
        try:
            async with httpx.AsyncClient() as client:
                # Construct query params for PostgREST
                params = {
                    "is_archived": "eq.false",
                    "select": "*",
                    "order": "date_posted.desc",
                    "limit": limit,
                    "offset": offset,
                }
                
                # Date filter (PostgREST format: gte.YYYY-MM-DD)
                since_date = (datetime.utcnow() - timedelta(days=date_range)).isoformat()
                params["date_posted"] = f"gte.{since_date}"
                
                # Verification status filter
                v_statuses = verification_status.split(",")
                params["verification_status"] = f"in.({','.join(v_statuses)})"
                
                if location:
                    params["location"] = f"ilike.*{location}*"
                
                if job_type:
                    params["job_type"] = f"eq.{job_type}"
                
                # Full text search (simplified for MVP fallback)
                if q:
                    # PostgREST or filtering: or=(job_title.ilike.*q*,company_name.ilike.*q*...)
                    params["or"] = f"(job_title.ilike.*{q}*,company_name.ilike.*{q}*,description.ilike.*{q}*)"

                headers = {
                    "apikey": settings.SUPABASE_KEY,
                    "Authorization": f"Bearer {settings.SUPABASE_KEY}",
                    "Prefer": "count=exact"
                }
                
                response = await client.get(
                    f"{settings.SUPABASE_URL.rstrip('/')}/rest/v1/jobs",
                    params=params,
                    headers=headers,
                    timeout=10
                )
                response.raise_for_status()
                
                data = response.json()
                content_range = response.headers.get("Content-Range", "0-0/0")
                total_count = int(content_range.split("/")[-1]) if "/" in content_range else len(data)
                
                results = [JobListItem.model_validate(j) for j in data]
                
                return {
                    "total": total_count,
                    "limit": limit,
                    "offset": offset,
                    "results": results
                }
        except Exception as rest_err:
            print(f"REST Fallback also failed: {rest_err}")
            raise HTTPException(status_code=500, detail=f"Service unavailable. DB: {str(db_err)}, REST: {str(rest_err)}")

@router.get("/{id}", response_model=JobDetail)
async def get_job(id: uuid.UUID, db: AsyncSession = Depends(get_session)):
    try:
        query = select(Job).where(Job.id == id, Job.is_archived == False)
        result = await db.execute(query)
        job = result.scalar_one_or_none()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return JobDetail.model_validate(job)
    except Exception as db_err:
        print(f"DB failed on get_job, fallback to REST: {db_err}")
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "apikey": settings.SUPABASE_KEY,
                    "Authorization": f"Bearer {settings.SUPABASE_KEY}"
                }
                response = await client.get(
                    f"{settings.SUPABASE_URL.rstrip('/')}/rest/v1/jobs",
                    params={"id": f"eq.{id}", "is_archived": "eq.false", "select": "*"},
                    headers=headers,
                    timeout=5
                )
                response.raise_for_status()
                data = response.json()
                if not data:
                    raise HTTPException(status_code=404, detail="Job not found")
                return JobDetail.model_validate(data[0])
        except HTTPException:
            raise
        except Exception as rest_err:
            raise HTTPException(status_code=500, detail=f"Service unavailable. DB: {str(db_err)}, REST: {str(rest_err)}")

@router.post("/{id}/report")
async def report_job(id: uuid.UUID, report: ReportCreate, db: AsyncSession = Depends(get_session)):
    query = select(Job).where(Job.id == id, Job.is_archived == False)
    result = await db.execute(query)
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    new_report = Report(job_id=id, reason=report.reason)
    db.add(new_report)
    await db.commit()
    
    # Auto-archive logic if reports >= 3 (MVP)
    # count_reports = await db.scalar(select(func.count(Report.id)).where(Report.job_id == id, Report.resolved == False))
    # if count_reports >= 3:
    #     job.is_archived = True
    #     await db.commit()
        
    return {"success": True, "message": "Report submitted. Thank you for helping keep Zero-Noise clean."}

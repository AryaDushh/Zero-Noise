import asyncio
from typing import List
from ..database import async_session_factory
from ..models.job import Job, VerificationStatus, JobType
from ..sources.apis.jsearch import JSearchSource
from .scam_filter import is_scam
from .deduplicator import generate_source_id
from sqlalchemy import select, update

async def run_full_aggregation():
    # Tier 2: JSearch (MVP)
    jsearch = JSearchSource()
    listings = await jsearch.fetch_jobs()
    
    async with async_session_factory() as db:
        for raw in listings:
            # 1. Deduplicate
            source_id = generate_source_id(raw)
            
            # Check if exists
            existing = await db.execute(select(Job).where(Job.source_id == source_id))
            if existing.scalar_one_or_none():
                continue
                
            # 2. Scam Filter
            if is_scam(raw):
                continue
                
            # 3. Truth Check (Basic for MVP)
            # For now, if it's from JSearch, let's assume unverified until we add ATS detection
            v_status = VerificationStatus.unverified
            
            # Simple check for Greenhouse/Lever in URL
            if any(domain in (raw.canonical_url or "") for domain in ["greenhouse.io", "lever.co", "workday.com"]):
                v_status = VerificationStatus.ats_verified

            # 4. Save to DB
            job = Job(
                source_id=source_id,
                job_title=raw.job_title,
                company_name=raw.company_name,
                original_url=raw.original_url,
                canonical_url=raw.canonical_url or raw.original_url,
                date_posted=raw.date_posted,
                location=raw.location,
                job_type=JobType(raw.job_type.value) if raw.job_type else JobType.full_time,
                salary_range=raw.salary_range,
                description=raw.description,
                description_length=len(raw.description),
                verification_status=v_status
            )
            db.add(job)
        
        await db.commit()
    
    # Tier 1 & 3 logic to follow...

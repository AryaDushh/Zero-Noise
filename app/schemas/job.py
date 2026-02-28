from pydantic import BaseModel, HttpUrl, Field, ConfigDict
from datetime import datetime
from typing import Optional, List
from ..models.job import JobType, VerificationStatus
import uuid

class JobBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    job_title: str
    company_name: str
    location: Optional[str] = None
    job_type: JobType
    salary_range: Optional[str] = None
    date_posted: datetime
    verification_status: VerificationStatus
    canonical_url: str

class JobListItem(JobBase):
    id: uuid.UUID
    freshness_label: Optional[str] = None
    company_logo_url: Optional[str] = None

class JobDetail(JobListItem):
    original_url: str
    description: str
    description_length: int
    is_archived: bool
    created_at: datetime

class JobListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    results: List[JobListItem]

class ReportCreate(BaseModel):
    reason: str = Field(..., min_length=10, max_length=1000)

class CompanySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: uuid.UUID
    name: str
    domain: Optional[str] = None
    careers_url: Optional[str] = None
    ats_platform: Optional[str] = None

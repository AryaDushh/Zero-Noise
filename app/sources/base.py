from abc import ABC, abstractmethod
from typing import List
from ..schemas.job import JobBase
from pydantic import BaseModel, HttpUrl, field_validator
from datetime import datetime
import enum

class JobTypeEnum(str, enum.Enum):
    full_time = "full_time"
    part_time = "part_time"
    contract = "contract"
    internship = "internship"

class RawJobListing(BaseModel):
    job_title: str
    company_name: str
    original_url: str
    canonical_url: str | None = None
    date_posted: datetime
    location: str | None = None
    job_type: JobTypeEnum | None = None
    salary_range: str | None = None
    description: str
    source_tier: int

    @field_validator('job_title')
    @classmethod
    def normalize_title(cls, v: str) -> str:
        return v.strip().title()

    @field_validator('company_name')
    @classmethod
    def normalize_company(cls, v: str) -> str:
        return v.strip().title()

    @field_validator('date_posted')
    @classmethod
    def must_be_recent(cls, v: datetime) -> datetime:
        from datetime import timezone
        if (datetime.now(timezone.utc) - v).days > 30:
            raise ValueError('Listing is older than 30 days')
        return v

    @field_validator('description')
    @classmethod
    def must_be_long_enough(cls, v: str) -> str:
        if len(v) < 300:
            raise ValueError('Description too short (<300 chars)')
        return v

class BaseSource(ABC):
    @abstractmethod
    async def fetch_jobs(self) -> List[RawJobListing]:
        pass

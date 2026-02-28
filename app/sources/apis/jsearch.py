import httpx
from typing import List
from ..base import BaseSource, RawJobListing, JobTypeEnum
from ...config import settings
from datetime import datetime

class JSearchSource(BaseSource):
    def __init__(self):
        self.url = "https://jsearch.p.rapidapi.com/search"
        self.headers = {
            "X-RapidAPI-Key": settings.RAPIDAPI_KEY,
            "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
        }

    async def fetch_jobs(self, query: str = "software engineer") -> List[RawJobListing]:
        if not settings.RAPIDAPI_KEY:
            return []
            
        params = {
            "query": query,
            "date_posted": "week",
            "num_pages": "1"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(self.url, headers=self.headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            listings = []
            for item in data.get("data", []):
                try:
                    listing = RawJobListing(
                        job_title=item.get("job_title", "Unknown"),
                        company_name=item.get("employer_name", "Unknown"),
                        original_url=item.get("job_apply_link", ""),
                        canonical_url=item.get("job_apply_link"),
                        date_posted=datetime.fromtimestamp(item.get("job_posted_at_timestamp", datetime.now().timestamp())),
                        location=f"{item.get('job_city', '')}, {item.get('job_state', '')}",
                        job_type=self._map_job_type(item.get("job_employment_type")),
                        salary_range=self._format_salary(item),
                        description=item.get("job_description", ""),
                        source_tier=2
                    )
                    listings.append(listing)
                except Exception as e:
                    # Log error and skip invalid listing
                    print(f"Error parsing listing: {e}")
                    continue
                    
            return listings

    def _map_job_type(self, type_str: str | None) -> JobTypeEnum:
        if not type_str: return JobTypeEnum.full_time
        type_str = type_str.lower()
        if "contract" in type_str: return JobTypeEnum.contract
        if "part" in type_str: return JobTypeEnum.part_time
        if "intern" in type_str: return JobTypeEnum.internship
        return JobTypeEnum.full_time

    def _format_salary(self, item: dict) -> str | None:
        min_s = item.get("job_min_salary")
        max_s = item.get("job_max_salary")
        curr = item.get("job_salary_currency", "USD")
        if min_s and max_s:
            return f"{curr} {min_s} - {max_s}"
        return None

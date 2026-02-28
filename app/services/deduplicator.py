import hashlib
from ..sources.base import RawJobListing

def generate_source_id(listing: RawJobListing) -> str:
    # Generate a stable hash based on company, title, and a snippet of description or original URL
    # Using company + title + original_url for most stable dedup
    raw = f"{listing.company_name}|{listing.job_title}|{listing.original_url}"
    return hashlib.sha256(raw.encode()).hexdigest()

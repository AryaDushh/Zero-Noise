import re
from ..sources.base import RawJobListing

SCAM_PATTERNS = [
    r'(telegram|whatsapp|signal)\s*(me|us|chat|interview|contact)',
    r'quick\s*cash|make\s*\$\d+\s*(per|a)\s*(day|hour|week)',
    r'limited\s*spots?|apply\s*before\s*it(\'|\')?s\s*too\s*late',
    r'urgent\s*hiring(?!\s+for\s+[a-z]+)',
    r'send\s*(cv|resume)\s*(to|via)\s*[\w.-]+@(gmail|yahoo|hotmail|outlook)\.com',
    r'no\s*experience\s*(needed|required|necessary)',
]

STRUCTURAL_RULES = [
    lambda text, desc: len(desc) < 300,
    lambda text, desc: sum(1 for c in desc if c.isupper()) / max(len(desc), 1) > 0.9,
]

def is_scam(listing: RawJobListing) -> bool:
    combined = f"{listing.job_title} {listing.company_name} {listing.description}"
    for pattern in SCAM_PATTERNS:
        if re.search(pattern, combined, re.IGNORECASE):
            return True
    for rule in STRUCTURAL_RULES:
        if rule(combined, listing.description):
            return True
    return False

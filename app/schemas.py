from pydantic import BaseModel
from typing import List, Literal, Optional, Dict

class Span(BaseModel):
    type: Literal["NAME","PHONE","EMAIL","ADDRESS","ID","DATE"]
    start: int
    end: int
    confidence: float
    mask: str

class RedactRequest(BaseModel):
    text: str
    language: Literal["vi","en"] = "vi"
    policy: str = "default"
    mode: Literal["mask","rewrite"] = "mask"

class RedactResponse(BaseModel):
    redacted_text: str
    spans: List[Span] = []
    utility_score: Optional[float] = None
    timings: Dict[str, float] = {}
    policy_version: str
    audit_id: str

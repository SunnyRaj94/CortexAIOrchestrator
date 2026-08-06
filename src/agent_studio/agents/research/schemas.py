from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    query: str
    depth: str = Field(
        default="simple", description="simple (1-2 queries) or deep (multi-query)"
    )
    output_file: Optional[str] = None


class ResearchResult(BaseModel):
    status: str
    query: str
    depth: str
    summary: str
    output_file: Optional[str] = None
    sources: List[Dict[str, Any]] = Field(default_factory=list)

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Dict, Any, Optional
import uuid

class CacheConfig(BaseModel):
    threshold: float = Field(default=0.95, ge=0.0, le=1.0)
    ttl_seconds: int = Field(default=3600, gt=0)
    max_entries: int = Field(default=1000, gt=0)

class CacheEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    prompt_hash: str
    embedding: List[float]
    response: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def is_expired(self, ttl_seconds: int) -> bool:
        return (datetime.utcnow() - self.created_at).total_seconds() > ttl_seconds
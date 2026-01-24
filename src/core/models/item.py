from uuid import UUID, uuid4
from typing import Optional, List
from pydantic import BaseModel, Field
from src.core.models.base import Status


class ForeshadowingItem(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    description: str
    status: Status = Status.OPEN
    chapter_introduced: int
    chapter_resolved: Optional[int] = None

    # New fields for Phase 1.2
    is_long_term: bool = True
    tags: List[str] = Field(default_factory=list)  # e.g., "Broken", "Lost", "Artifact"
    current_location: Optional[str] = None
    owner: Optional[str] = None

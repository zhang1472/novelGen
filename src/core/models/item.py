from uuid import UUID, uuid4
from typing import Optional
from pydantic import BaseModel, Field
from src.core.models.base import Status


class ForeshadowingItem(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    description: str
    status: Status = Status.OPEN
    chapter_introduced: int
    chapter_resolved: Optional[int] = None

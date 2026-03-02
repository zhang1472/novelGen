from enum import Enum
from typing import List

from pydantic import BaseModel, Field


class ReviewStatus(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"


class Scene(BaseModel):
    scene_number: int = Field(..., ge=1)
    purpose: str = ""
    pov: str = ""
    setting: str = ""
    beats: List[str] = Field(default_factory=list)
    outcome: str = ""


class ChapterPlan(BaseModel):
    chapter_number: int = Field(..., ge=1)
    title: str = ""
    summary: str = ""
    goal: str = ""
    conflict: str = ""
    turning_point: str = ""
    scenes: List[Scene] = Field(default_factory=list)


class MasterPlot(BaseModel):
    vision: str = ""
    arc: str = ""
    theme: str = ""
    chapters: List[ChapterPlan] = Field(default_factory=list)


class ReviewDecision(BaseModel):
    status: ReviewStatus
    feedback: str = ""
    issues: List[str] = Field(default_factory=list)
    required_fixes: List[str] = Field(default_factory=list)

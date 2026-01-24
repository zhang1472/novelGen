from typing import List, Dict
from pydantic import BaseModel


class TimeLedger(BaseModel):
    story_time_days: int = 0
    discourse_log: List[Dict] = []

    def advance_time(self, days: int):
        self.story_time_days += days

    def record_discourse_step(self, chapter: int, summary: str):
        self.discourse_log.append({"chapter": chapter, "summary": summary})

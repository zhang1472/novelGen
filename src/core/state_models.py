from enum import Enum
from typing import List, Dict, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field


class Status(str, Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"
    DISCARDED = "DISCARDED"


class ForeshadowingItem(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    description: str
    status: Status = Status.OPEN
    chapter_introduced: int
    chapter_resolved: Optional[int] = None


class ChekhovRegister(BaseModel):
    items: List[ForeshadowingItem] = []

    def add_item(self, item: ForeshadowingItem):
        self.items.append(item)

    def update_status(
        self, item_id: UUID, status: Status, chapter_resolved: Optional[int] = None
    ):
        for item in self.items:
            if item.id == item_id:
                item.status = status
                if chapter_resolved is not None:
                    item.chapter_resolved = chapter_resolved
                break


class TimeLedger(BaseModel):
    story_time_days: int = 0
    discourse_log: List[Dict] = []

    def advance_time(self, days: int):
        self.story_time_days += days

    def record_discourse_step(self, chapter: int, summary: str):
        self.discourse_log.append({"chapter": chapter, "summary": summary})


class RelationshipGraph(BaseModel):
    # simple adjacency list: source -> target -> score

    adj_matrix: Dict[str, Dict[str, int]] = {}

    def update_relationship(self, source: str, target: str, value: int):
        if source not in self.adj_matrix:
            self.adj_matrix[source] = {}

        current = self.adj_matrix[source].get(target, 0)

        self.adj_matrix[source][target] = current + value

    def get_relationship(self, source: str, target: str) -> int:
        return self.adj_matrix.get(source, {}).get(target, 0)


class GlobalState(BaseModel):
    chekhov_register: ChekhovRegister = Field(default_factory=ChekhovRegister)

    time_ledger: TimeLedger = Field(default_factory=TimeLedger)

    relationship_graph: RelationshipGraph = Field(default_factory=RelationshipGraph)

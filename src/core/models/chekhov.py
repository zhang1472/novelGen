from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel
from src.core.models.base import Status
from src.core.models.item import ForeshadowingItem


class ChekhovRegister(BaseModel):
    items: List[ForeshadowingItem] = []

    def add_item(self, item: ForeshadowingItem):
        self.items.append(item)

    def update_status(
        self, item_id: UUID, status: Status, chapter_resolved: Optional[int] = None
    ) -> bool:
        for item in self.items:
            if item.id == item_id:
                item.status = status
                if chapter_resolved is not None:
                    item.chapter_resolved = chapter_resolved
                return True
        return False

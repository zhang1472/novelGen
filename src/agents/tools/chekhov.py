from typing import Optional
from uuid import UUID
from src.agents.tools.base import StateTool
from src.core.models import Status, ForeshadowingItem


class ReadChekhovRegisterTool(StateTool):
    name: str = "read_chekhov_register"
    description: str = "Reads the current list of foreshadowing items (Chekhov's guns)."

    def _run(self) -> str:
        if not self.state.chekhov_register.items:
            return "The Chekhov Register is empty."
        return str(self.state.chekhov_register.items)


class UpdateChekhovRegisterTool(StateTool):
    name: str = "update_chekhov_register"
    description: str = "Adds or updates a foreshadowing item in the register."

    def _run(
        self,
        description: str,
        status: str = "OPEN",
        item_id: Optional[str] = None,
        chapter: int = 1,
    ) -> str:
        if item_id:
            self.state.chekhov_register.update_status(
                UUID(item_id),
                Status(status),
                chapter_resolved=chapter if status == "RESOLVED" else None,
            )
            return f"Updated item {item_id} to status {status}."
        else:
            item = ForeshadowingItem(
                description=description,
                status=Status(status),
                chapter_introduced=chapter,
            )
            self.state.chekhov_register.add_item(item)
            return f"Added new item: {description} (ID: {item.id})"

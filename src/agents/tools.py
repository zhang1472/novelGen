from typing import Optional
from pydantic import Field
from crewai.tools import BaseTool
from src.core.state_models import GlobalState, Status, ForeshadowingItem
from uuid import UUID


class StateTool(BaseTool):
    state: GlobalState = Field(..., description="The global state of the narrative")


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


class ReadTimeLedgerTool(StateTool):
    name: str = "read_time_ledger"
    description: str = "Reads the current story time and discourse log."

    def _run(self) -> str:
        return f"Story Time: {self.state.time_ledger.story_time_days} days. Log: {self.state.time_ledger.discourse_log}"


class UpdateTimeLedgerTool(StateTool):
    name: str = "update_time_ledger"
    description: str = "Advances story time or records a discourse step."

    def _run(
        self,
        days: Optional[int] = None,
        chapter: Optional[int] = None,
        summary: Optional[str] = None,
    ) -> str:
        if days is not None:
            self.state.time_ledger.advance_time(days)
        if chapter is not None and summary is not None:
            self.state.time_ledger.record_discourse_step(chapter, summary)
        return "Time ledger updated."


class ReadRelationshipGraphTool(StateTool):
    name: str = "read_relationship_graph"
    description: str = "Reads the current relationship sentiments between characters."

    def _run(self) -> str:
        if not self.state.relationship_graph.adj_matrix:
            return "No relationships recorded yet."
        return str(self.state.relationship_graph.adj_matrix)


class UpdateRelationshipGraphTool(StateTool):
    name: str = "update_relationship_graph"
    description: str = (
        "Updates the relationship sentiment between two characters (cumulative)."
    )

    def _run(self, source: str, target: str, delta: int) -> str:
        self.state.relationship_graph.update_relationship(source, target, delta)
        return f"Updated relationship from {source} to {target} by {delta}."

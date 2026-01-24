from typing import Optional
from src.agents.tools.base import StateTool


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

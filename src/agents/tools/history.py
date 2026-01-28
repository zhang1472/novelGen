from src.agents.tools.base import StateTool
from src.core.manager.state_manager import StateManager


class ReadHistoryTool(StateTool):
    name: str = "read_history"
    description: str = (
        "Retrieves the state from a specific past chapter. "
        "Useful for checking long-term consistency or retrieving forgotten details."
    )

    def _run(self, chapter_number: int) -> str:
        manager = StateManager(storage_dir="data")
        historical_state = manager.load_history(chapter_number)

        if not historical_state:
            return f"No history found for Chapter {chapter_number}."

        output = [
            f"--- STATE AT END OF CHAPTER {chapter_number} ---",
            f"Chekhov Items: {len(historical_state.chekhov_register.items)}",
            f"Relationships: {len(historical_state.relationship_graph.adj_matrix)}",
            f"Time: {historical_state.time_ledger.current_time}",
            historical_state.model_dump_json(indent=2),
        ]
        return "\n".join(output)

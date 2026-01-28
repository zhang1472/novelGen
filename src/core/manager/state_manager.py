from pathlib import Path
from src.core.models.global_state import GlobalState


class StateManager:
    def __init__(self, storage_dir: str = "data"):
        self.storage_dir = Path(storage_dir)
        self.history_dir = self.storage_dir / "history"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.history_dir.mkdir(parents=True, exist_ok=True)

    def save_state(
        self, state: GlobalState, chapter_num: int = None, filename: str = "state.json"
    ):
        path = self.storage_dir / filename

        # Serialize once
        json_data = state.model_dump_json(indent=2)

        with open(path, "w", encoding="utf-8") as f:
            f.write(json_data)

        # Versioning
        if chapter_num is not None:
            history_path = self.history_dir / f"state_ch{chapter_num}.json"
            with open(history_path, "w", encoding="utf-8") as f:
                f.write(json_data)

    def load_state(self, filename: str = "state.json") -> GlobalState:
        path = self.storage_dir / filename
        if not path.exists():
            return GlobalState()
        with open(path, "r", encoding="utf-8") as f:
            return GlobalState.model_validate_json(f.read())

    def load_history(self, chapter_num: int) -> GlobalState | None:
        path = self.history_dir / f"state_ch{chapter_num}.json"
        if not path.exists():
            return None
        with open(path, "r", encoding="utf-8") as f:
            return GlobalState.model_validate_json(f.read())

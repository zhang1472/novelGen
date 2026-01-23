import json
from pathlib import Path
from src.core.state_models import GlobalState

class StateManager:
    def __init__(self, storage_dir: str = "data"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def save_state(self, state: GlobalState, filename: str = "state.json"):
        path = self.storage_dir / filename
        with open(path, "w", encoding="utf-8") as f:
            f.write(state.model_dump_json(indent=2))

    def load_state(self, filename: str = "state.json") -> GlobalState:
        path = self.storage_dir / filename
        if not path.exists():
            return GlobalState()
        with open(path, "r", encoding="utf-8") as f:
            return GlobalState.model_validate_json(f.read())

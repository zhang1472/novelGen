import yaml
from pathlib import Path
from typing import Dict, Any


def load_config(path: str = "config.yaml") -> Dict[str, Any]:
    config_path = Path(path)
    if not config_path.exists():
        return {}
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


CONFIG = load_config()


def get_model_for_role(role: str) -> str:
    model_config = CONFIG.get("model_config", {})
    default_model = model_config.get("default", "gpt-4o")
    return model_config.get(role.lower(), default_model)

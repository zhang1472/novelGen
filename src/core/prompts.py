from jinja2 import Environment, FileSystemLoader, select_autoescape
from pathlib import Path
from typing import Any, Dict


class PromptEngine:
    def __init__(self, base_dir: str = "prompts"):
        self.base_dir = Path(base_dir)
        self.env = Environment(
            loader=FileSystemLoader(str(self.base_dir)),
            autoescape=select_autoescape(),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        """
        Renders a template with the given context.
        template_name should be relative to base_dir (e.g., 'system/director.j2')
        """
        template = self.env.get_template(template_name)
        return template.render(**context)


# Global instance
engine = PromptEngine()

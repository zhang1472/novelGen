from pathlib import Path
from src.agents.tools.base import StateTool


class ReadChapterTextTool(StateTool):
    name: str = "read_chapter_text"
    description: str = (
        "Reads the full prose text of a specific past chapter. "
        "Useful when you need context about a relationship event or plot point "
        "referenced in the state (e.g., 'Last updated in Ch3')."
    )

    def _run(self, chapter_number: int) -> str:
        # Assuming standard path structure from main.py
        # data/chapters/chapter_{chapter_number}.md
        # The base StateTool doesn't know about 'data_dir', but StateManager uses 'data'.
        # We'll assume relative path 'data/chapters' for now to keep it simple,
        # matching the pattern in ReadHistoryTool.

        chapter_path = Path("data") / "chapters" / f"chapter_{chapter_number}.md"

        if not chapter_path.exists():
            return f"Chapter {chapter_number} text not found."

        with open(chapter_path, "r", encoding="utf-8") as f:
            content = f.read()

        return f"--- CHAPTER {chapter_number} TEXT ---\n{content}"

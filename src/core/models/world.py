from pydantic import BaseModel
from typing import List


class WorldFact(BaseModel):
    category: str  # Geography, Magic, History, etc.
    description: str
    is_immutable: bool = True


class WorldBible(BaseModel):
    facts: List[WorldFact] = []

    def add_fact(self, category: str, description: str, is_immutable: bool = True):
        self.facts.append(
            WorldFact(
                category=category, description=description, is_immutable=is_immutable
            )
        )

    def get_context_string(self) -> str:
        if not self.facts:
            return "No world facts established."
        return "\n".join(f"- [{f.category}] {f.description}" for f in self.facts)

from pydantic import BaseModel, Field
from typing import List
from src.core.models.chekhov import ChekhovRegister
from src.core.models.time import TimeLedger
from src.core.models.graph import RelationshipGraph
from src.core.models.world import WorldBible
from src.core.models.character import CharacterProfile


class GlobalState(BaseModel):
    chekhov_register: ChekhovRegister = Field(default_factory=ChekhovRegister)
    time_ledger: TimeLedger = Field(default_factory=TimeLedger)
    relationship_graph: RelationshipGraph = Field(default_factory=RelationshipGraph)
    world_bible: WorldBible = Field(default_factory=WorldBible)
    characters: List[CharacterProfile] = Field(default_factory=list)

    def get_character(self, name: str) -> CharacterProfile | None:
        for char in self.characters:
            if char.name == name:
                return char
        return None

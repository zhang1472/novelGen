from pydantic import BaseModel, Field
from src.core.models.chekhov import ChekhovRegister
from src.core.models.time import TimeLedger
from src.core.models.graph import RelationshipGraph


class GlobalState(BaseModel):
    chekhov_register: ChekhovRegister = Field(default_factory=ChekhovRegister)
    time_ledger: TimeLedger = Field(default_factory=TimeLedger)
    relationship_graph: RelationshipGraph = Field(default_factory=RelationshipGraph)

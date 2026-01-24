from typing import Dict
from pydantic import BaseModel


class RelationshipGraph(BaseModel):
    # simple adjacency list: source -> target -> score

    adj_matrix: Dict[str, Dict[str, int]] = {}

    def update_relationship(self, source: str, target: str, value: int):
        if source not in self.adj_matrix:
            self.adj_matrix[source] = {}

        current = self.adj_matrix[source].get(target, 0)

        self.adj_matrix[source][target] = current + value

    def get_relationship(self, source: str, target: str) -> int:
        return self.adj_matrix.get(source, {}).get(target, 0)

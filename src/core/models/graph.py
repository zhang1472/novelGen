from typing import Dict, Optional
from pydantic import BaseModel, Field


class RelationshipMetric(BaseModel):
    value: int = 0
    last_update: int = 0  # Chapter number
    summary: Optional[str] = None  # Summary of the event that updated this metric


class RelationshipConnection(BaseModel):
    # Map dimension name (e.g., "romance", "trust", "hate") to the metric
    metrics: Dict[str, RelationshipMetric] = Field(default_factory=dict)

    def get_metric(self, dimension: str) -> RelationshipMetric:
        if dimension not in self.metrics:
            self.metrics[dimension] = RelationshipMetric()
        return self.metrics[dimension]

    def update_metric(
        self, dimension: str, chapter: int, delta: int, summary: Optional[str] = None
    ):
        metric = self.get_metric(dimension)
        metric.value += delta
        metric.last_update = chapter
        if summary:
            metric.summary = summary


class RelationshipGraph(BaseModel):
    # Adjacency list: source -> target -> Connection
    adj_matrix: Dict[str, Dict[str, RelationshipConnection]] = {}

    def update_relationship(
        self,
        source: str,
        target: str,
        chapter: int,
        dimension: str = "general",
        delta: int = 0,
        summary: Optional[str] = None,
    ):
        if source not in self.adj_matrix:
            self.adj_matrix[source] = {}

        if target not in self.adj_matrix[source]:
            self.adj_matrix[source][target] = RelationshipConnection()

        connection = self.adj_matrix[source][target]
        connection.update_metric(dimension, chapter, delta, summary)

    def get_connection(self, source: str, target: str) -> RelationshipConnection:
        return self.adj_matrix.get(source, {}).get(target, RelationshipConnection())

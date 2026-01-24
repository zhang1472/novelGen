from src.agents.tools.base import StateTool


class ReadRelationshipGraphTool(StateTool):
    name: str = "read_relationship_graph"
    description: str = "Reads the current relationship sentiments between characters."

    def _run(self) -> str:
        if not self.state.relationship_graph.adj_matrix:
            return "No relationships recorded yet."
        return str(self.state.relationship_graph.adj_matrix)


class UpdateRelationshipGraphTool(StateTool):
    name: str = "update_relationship_graph"
    description: str = (
        "Updates the relationship sentiment between two characters (cumulative)."
    )

    def _run(self, source: str, target: str, delta: int) -> str:
        self.state.relationship_graph.update_relationship(source, target, delta)
        return f"Updated relationship from {source} to {target} by {delta}."

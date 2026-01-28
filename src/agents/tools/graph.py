from typing import Optional
from src.agents.tools.base import StateTool


class ReadRelationshipGraphTool(StateTool):
    name: str = "read_relationship_graph"
    description: str = "Reads the current multi-dimensional relationship sentiments between characters."

    def _run(self) -> str:
        if not self.state.relationship_graph.adj_matrix:
            return "No relationships recorded yet."

        output = []
        for src, targets in self.state.relationship_graph.adj_matrix.items():
            for tgt, conn in targets.items():
                if not conn.metrics:
                    continue

                # Format: Alice -> Bob
                #   - trust: 10 [Ch1] (Summary)
                #   - romance: 5 [Ch2] (Summary)
                lines = [f"{src} -> {tgt}:"]
                for dim, metric in conn.metrics.items():
                    summary_str = f" ({metric.summary})" if metric.summary else ""
                    lines.append(
                        f"  - {dim}: {metric.value} [Ch{metric.last_update}]{summary_str}"
                    )
                output.append("\n".join(lines))

        return "\n\n".join(output)


class UpdateRelationshipGraphTool(StateTool):
    name: str = "update_relationship_graph"
    description: str = (
        "Updates a specific dimension of the relationship between two characters. "
        "Requires chapter number and dimension (e.g., 'trust', 'romance', 'general')."
    )

    def _run(
        self,
        source: str,
        target: str,
        chapter: int,
        dimension: str = "general",
        delta: int = 0,
        summary: Optional[str] = None,
    ) -> str:
        self.state.relationship_graph.update_relationship(
            source, target, chapter, dimension, delta, summary
        )
        msg = (
            f"Updated '{dimension}' for {source}->{target} (Ch{chapter}): Delta {delta}"
        )
        if summary:
            msg += f", Summary: '{summary}'"
        return msg

from crewai import Agent, LLM
from src.agents.tools import (
    ReadChekhovRegisterTool,
    UpdateChekhovRegisterTool,
    ReadTimeLedgerTool,
    UpdateTimeLedgerTool,
    ReadRelationshipGraphTool,
    UpdateRelationshipGraphTool,
)
from src.core.models import GlobalState
from src.config import get_model_for_role


class NarrativeAgents:
    def __init__(self, state: GlobalState):
        self.state = state
        self.tools = [
            ReadChekhovRegisterTool(state=state),
            UpdateChekhovRegisterTool(state=state),
            ReadTimeLedgerTool(state=state),
            UpdateTimeLedgerTool(state=state),
            ReadRelationshipGraphTool(state=state),
            UpdateRelationshipGraphTool(state=state),
        ]

    def _get_llm(self, role: str):
        model_name = get_model_for_role(role)
        # Using CrewAI's LLM class or string reference.
        # CrewAI supports string model names directly in Agent(llm=...) usually,
        # or via override.
        # However, to be safe and consistent with previous setup (which relied on env vars or default),
        # we will explicitly pass the model name if CrewAI accepts it, or rely on LLM object.
        # Assuming typical CrewAI usage:
        return LLM(model=model_name)

    def director(self) -> Agent:
        return Agent(
            role="Director",
            goal="Manage the narrative arc and ensure a compelling story progression.",
            backstory="You are a master storyteller, focusing on pacing, emotional beats, and the overall structure of the novella.",
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("director"),
        )

    def architect(self) -> Agent:
        return Agent(
            role="Architect",
            goal="Enforce logical consistency and track narrative constraints.",
            backstory="You are the gatekeeper of logic. You ensure that the story follows the established rules, tracks 'Chekhov's Guns', and maintains a consistent timeline.",
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("architect"),
        )

    def writer(self) -> Agent:
        return Agent(
            role="Writer",
            goal="Generate high-quality prose for the novella based on the outline and constraints.",
            backstory="You are a gifted novelist. Your prose is evocative and descriptive, but you must strictly follow the constraints provided by the Architect.",
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("writer"),
        )

    def observer(self) -> Agent:
        return Agent(
            role="Observer",
            goal="Extract and update the global state from the generated narrative text.",
            backstory="You are a detail-oriented analyst. After each chapter, you identify changes in character relationships, advances in time, and the resolution of foreshadowing items to update the state.",
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("observer"),
        )

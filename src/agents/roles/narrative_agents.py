import os
from crewai import Agent, LLM
from src.agents.tools import (
    ReadChekhovRegisterTool,
    UpdateChekhovRegisterTool,
    ReadTimeLedgerTool,
    UpdateTimeLedgerTool,
    ReadRelationshipGraphTool,
    UpdateRelationshipGraphTool,
    ReadHistoryTool,
    ReadChapterTextTool,
)
from src.core.models import GlobalState
from src.config import get_model_for_role
from src.core.prompts import engine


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
            ReadHistoryTool(state=state),
            ReadChapterTextTool(state=state),
        ]

    def _get_llm(self, role: str):
        model_name = get_model_for_role(role)
        # Force OpenAI provider for the proxy and ensure base_url is used
        return LLM(model=f"openai/{model_name}", base_url=os.getenv("OPENAI_API_BASE"))

    def director(self) -> Agent:
        backstory = engine.render(
            "system/director.j2",
            {
                "world_bible": self.state.world_bible.get_context_string(),
            },
        )
        return Agent(
            role="Director",
            goal="Manage the narrative arc and ensure a compelling story progression.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("director"),
        )

    def architect(self) -> Agent:
        backstory = engine.render(
            "system/architect.j2",
            {
                "world_bible": self.state.world_bible.get_context_string(),
            },
        )
        return Agent(
            role="Architect",
            goal="Enforce logical consistency and track narrative constraints.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("architect"),
        )

    def writer(self) -> Agent:
        # For the writer, we might want to include character voices in the backstory
        character_context = "\n".join(
            [
                f"{c.name}: {', '.join(c.voice.speech_patterns)}"
                for c in self.state.characters
            ]
        )
        backstory = engine.render(
            "system/writer.j2",
            {
                "world_bible": self.state.world_bible.get_context_string(),
                "character_voices": character_context,
            },
        )
        return Agent(
            role="Writer",
            goal="Generate high-quality prose for the novella based on the outline and constraints.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("writer"),
        )

    def observer(self) -> Agent:
        backstory = engine.render("system/observer.j2", {})
        return Agent(
            role="Observer",
            goal="Extract and update the global state from the generated narrative text.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("observer"),
        )

    def editor(self) -> Agent:
        backstory = engine.render("system/editor.j2", {})
        return Agent(
            role="Editor",
            goal="Review the chapter text for quality, consistency, and style.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("editor"),
        )

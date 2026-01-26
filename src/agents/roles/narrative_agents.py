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
        # Added timeout and max_tokens for stability
        
        # If the model name doesn't specify a provider (no slash), assume it needs to be routed via OpenAI protocol
        # for the custom proxy. If it already has a slash (e.g. 'openai/gpt-4'), leave it alone or handle accordingly.
        # But for this specific proxy setup, everything acts like OpenAI.
        if "/" not in model_name:
            model_name = f"openai/{model_name}"
            
        return LLM(
            model=model_name,
            base_url=os.getenv("OPENAI_API_BASE"),
            timeout=600,  # 10 minutes for long prose
            max_tokens=4000,  # Enough for 1000+ words
        )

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
            max_rpm=10,
            max_iter=3,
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
        backstory = engine.render("system/observer.j2", dict())
        return Agent(
            role="Observer",
            goal="Extract and update the global state from the generated narrative text.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("observer"),
        )

    def logic_editor(self) -> Agent:
        backstory = engine.render("system/logic_editor.j2", dict())
        return Agent(
            role="LogicEditor",
            goal="Ensure plot consistency, character logic, and adherence to constraints.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("logic_editor"),
        )

    def style_editor(self) -> Agent:
        backstory = engine.render("system/style_editor.j2", dict())
        return Agent(
            role="StyleEditor",
            goal="Refine the prose to high literary standards, removing AI-isms and clichés.",
            backstory=backstory,
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            llm=self._get_llm("style_editor"),
        )

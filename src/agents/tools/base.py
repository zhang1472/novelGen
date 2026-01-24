from crewai.tools import BaseTool
from pydantic import Field
from src.core.models import GlobalState


class StateTool(BaseTool):
    state: GlobalState = Field(..., description="The global state of the narrative")

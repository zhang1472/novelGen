import os
import sys
# Pre-import modules to prevent "can't register atexit after shutdown" error in Python 3.13
try:
    import concurrent.futures.process
    import apscheduler.schedulers.asyncio
except ImportError:
    pass

import litellm
from dotenv import load_dotenv
from src.core.orchestrator import StoryOrchestrator

# Disable LiteLLM telemetry and logging to prevent shutdown crashes
os.environ["LITELLM_TELEMETRY"] = "False"
litellm.telemetry = False
litellm.callbacks = []

load_dotenv()

# Map custom env vars to standard ones for CrewAI/LangChain
if os.getenv("API_KEY"):
    os.environ["OPENAI_API_KEY"] = os.getenv("API_KEY")

# Support for Anthropic if key is present (either as ANTHROPIC_API_KEY or generic API_KEY if using proxy)
if os.getenv("ANTHROPIC_API_KEY"):
    pass  # Already set
elif os.getenv("API_KEY") and "ant" in os.getenv("API_KEY", ""):
    os.environ["ANTHROPIC_API_KEY"] = os.getenv("API_KEY")

if os.getenv("API_BASE_URL"):
    base_url = os.getenv("API_BASE_URL")
    if not base_url.endswith("/v1") and not base_url.endswith("/v1/"):
        if base_url.endswith("/"):
            base_url += "v1"
        else:
            base_url += "/v1"
    os.environ["OPENAI_API_BASE"] = base_url

if __name__ == "__main__":
    # Initialize and run the Phase 2 Orchestrator
    orchestrator = StoryOrchestrator(total_chapters=3, data_dir="data")
    orchestrator.run_chapter_loop()

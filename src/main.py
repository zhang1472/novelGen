import os
from dotenv import load_dotenv
from crewai import Crew
from src.core.state_manager import StateManager
from src.agents.definitions import NarrativeAgents
from src.agents.tasks import NarrativeTasks
from pathlib import Path

load_dotenv()

# Map custom env vars to standard ones for CrewAI/LangChain
if os.getenv("API_KEY"):
    os.environ["OPENAI_API_KEY"] = os.getenv("API_KEY")
if os.getenv("API_BASE_URL"):
    os.environ["OPENAI_API_BASE"] = os.getenv("API_BASE_URL")
# Default model if not specified
if not os.getenv("OPENAI_MODEL_NAME"):
    os.environ["OPENAI_MODEL_NAME"] = (
        "gpt-4o"  # or whatever is supported by the custom endpoint
    )


class IterativeGenerationLoop:
    def __init__(self, total_chapters: int = 3):
        self.total_chapters = total_chapters
        self.state_manager = StateManager()
        self.state = self.state_manager.load_state()
        self.agents_factory = NarrativeAgents(self.state)
        self.tasks_factory = NarrativeTasks()

    def run(self):
        for chapter in range(1, self.total_chapters + 1):
            print(f"\n--- Generating Chapter {chapter} ---")

            # 1. Initialize Agents
            director = self.agents_factory.director()
            architect = self.agents_factory.architect()
            writer = self.agents_factory.writer()
            observer = self.agents_factory.observer()

            # 2. Define Tasks for this chapter
            # We run them in a way that output passes through
            # In CrewAI, we can chain tasks in a Crew

            task_arch = self.tasks_factory.architect_task(architect, chapter)

            # Since we need to pass outputs, and CrewAI sequential process passes full context
            # we can just put them in order.

            # However, to be explicit about passing constraints and outlines:
            # We'll run them and use results.

            crew_arch = Crew(agents=[architect], tasks=[task_arch], verbose=True)
            constraints = crew_arch.kickoff()

            task_dir = self.tasks_factory.director_task(director, constraints, chapter)
            crew_dir = Crew(agents=[director], tasks=[task_dir], verbose=True)
            outline = crew_dir.kickoff()

            task_write = self.tasks_factory.writer_task(
                writer, outline, constraints, chapter
            )
            crew_write = Crew(agents=[writer], tasks=[task_write], verbose=True)
            chapter_text = crew_write.kickoff()

            # Save chapter text
            self.save_chapter(chapter, chapter_text)

            task_obs = self.tasks_factory.observer_task(observer, chapter_text, chapter)
            crew_obs = Crew(agents=[observer], tasks=[task_obs], verbose=True)
            crew_obs.kickoff()

            # 3. Save State
            self.state_manager.save_state(self.state)
            print(f"--- Chapter {chapter} Complete ---\n")

    def save_chapter(self, chapter_num: int, text: str):
        output_dir = Path("data/chapters")
        output_dir.mkdir(parents=True, exist_ok=True)
        with open(output_dir / f"chapter_{chapter_num}.md", "w", encoding="utf-8") as f:
            f.write(str(text))


if __name__ == "__main__":
    loop = IterativeGenerationLoop(total_chapters=3)
    loop.run()

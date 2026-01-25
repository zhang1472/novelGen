import os
from dotenv import load_dotenv
from crewai import Crew
from src.core.manager import StateManager
from src.agents.roles import NarrativeAgents
from src.agents.tasks import NarrativeTasks
from pathlib import Path
import datetime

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

# Default model if not specified
if not os.getenv("OPENAI_MODEL_NAME"):
    os.environ["OPENAI_MODEL_NAME"] = "gpt-4o"


class IterativeGenerationLoop:
    def __init__(self, total_chapters: int = 3, data_dir: str = "data"):
        self.total_chapters = total_chapters
        # Use absolute path to avoid CWD issues
        self.data_dir = Path(data_dir).resolve()
        self.logs_dir = self.data_dir / "logs"

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        self.state_manager = StateManager(storage_dir=str(self.data_dir))
        self.state = self.state_manager.load_state()
        self.agents_factory = NarrativeAgents(self.state)
        self.tasks_factory = NarrativeTasks()

    def log_agent_execution(self, chapter: int, role: str, task_desc: str, output: str):
        # Ensure log dir exists just in case
        if not self.logs_dir.exists():
            self.logs_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_ch{chapter}_{role}.txt"
        log_path = self.logs_dir / filename

        content = f"""--- METADATA ---
Timestamp: {timestamp}
Chapter: {chapter}
Role: {role}

--- INPUT (TASK) ---
{task_desc}

--- OUTPUT (RESULT) ---
{output}
"""
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(content)

    def run(self):
        # 0. Generate Master Plot first if it doesn't exist
        director = self.agents_factory.director()
        master_plot_path = self.data_dir / "master_plot.txt"

        if master_plot_path.exists():
            with open(master_plot_path, "r", encoding="utf-8") as f:
                master_plot = f.read()
        else:
            print("\n--- Generating Master Plot ---")
            task_mp = self.tasks_factory.master_plot_task(director, self.total_chapters)
            crew_mp = Crew(agents=[director], tasks=[task_mp], verbose=True)
            master_plot = str(crew_mp.kickoff())

            self.log_agent_execution(
                0, "Director_MasterPlot", task_mp.description, master_plot
            )

            with open(master_plot_path, "w", encoding="utf-8") as f:
                f.write(master_plot)

        for chapter in range(1, self.total_chapters + 1):
            chapter_file = self.data_dir / "chapters" / f"chapter_{chapter}.md"
            if chapter_file.exists():
                print(f"Chapter {chapter} already exists. Skipping.")
                continue

            print(f"\n--- Generating Chapter {chapter} ---")

            # 1. Initialize Agents
            director = self.agents_factory.director()
            architect = self.agents_factory.architect()
            writer = self.agents_factory.writer()
            observer = self.agents_factory.observer()
            editor = self.agents_factory.editor()

            # 2. Architect Constraints
            task_arch = self.tasks_factory.architect_task(
                architect, chapter, master_plot
            )
            crew_arch = Crew(agents=[architect], tasks=[task_arch], verbose=True)
            constraints = str(crew_arch.kickoff())
            self.log_agent_execution(
                chapter, "Architect", task_arch.description, constraints
            )

            # 3. Director Outline
            task_dir = self.tasks_factory.director_task(
                director, constraints, chapter, master_plot
            )
            crew_dir = Crew(agents=[director], tasks=[task_dir], verbose=True)
            outline = str(crew_dir.kickoff())
            self.log_agent_execution(chapter, "Director", task_dir.description, outline)

            # 4. Writer Prose Loop (with Editor)
            chapter_text = ""
            feedback = ""
            max_retries = 2

            for attempt in range(max_retries + 1):
                print(f"  > Drafting attempt {attempt + 1}/{max_retries + 1}")

                # Write
                task_write = self.tasks_factory.writer_task(
                    writer, outline, constraints, chapter, feedback
                )
                crew_write = Crew(agents=[writer], tasks=[task_write], verbose=True)
                chapter_text = str(crew_write.kickoff())
                self.log_agent_execution(
                    chapter,
                    f"Writer_Attempt_{attempt + 1}",
                    task_write.description,
                    chapter_text,
                )

                # Edit
                print("  > Editor reviewing...")
                task_edit = self.tasks_factory.editor_task(
                    editor, chapter_text, outline, constraints, chapter
                )
                crew_edit = Crew(agents=[editor], tasks=[task_edit], verbose=True)
                edit_result = str(crew_edit.kickoff())
                self.log_agent_execution(
                    chapter,
                    f"Editor_Attempt_{attempt + 1}",
                    task_edit.description,
                    edit_result,
                )

                if "APPROVE" in edit_result:
                    print("  > Editor APPROVED.")
                    break
                else:
                    print("  > Editor REJECTED.")
                    feedback = edit_result
                    if attempt == max_retries:
                        print("  > Max retries reached. Proceeding with best effort.")

            # Save chapter text
            self.save_chapter(chapter, chapter_text)

            # 5. Observer State Update
            task_obs = self.tasks_factory.observer_task(observer, chapter_text, chapter)
            crew_obs = Crew(agents=[observer], tasks=[task_obs], verbose=True)
            obs_result = str(crew_obs.kickoff())
            self.log_agent_execution(
                chapter, "Observer", task_obs.description, obs_result
            )

            # 6. Save State (Versioned)
            self.state_manager.save_state(self.state, chapter_num=chapter)

            print(f"--- Chapter {chapter} Complete ---\n")

    def save_chapter(self, chapter_num: int, text: str):
        output_dir = self.data_dir / "chapters"
        output_dir.mkdir(parents=True, exist_ok=True)
        with open(output_dir / f"chapter_{chapter_num}.md", "w", encoding="utf-8") as f:
            f.write(str(text))


if __name__ == "__main__":
    loop = IterativeGenerationLoop(total_chapters=3)
    loop.run()

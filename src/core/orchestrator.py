import datetime
from pathlib import Path
from crewai import Crew
from src.core.manager import StateManager
from src.agents.roles import NarrativeAgents
from src.agents.tasks import NarrativeTasks


class StoryOrchestrator:
    def __init__(self, total_chapters: int = 3, data_dir: str = "data"):
        self.total_chapters = total_chapters
        self.data_dir = Path(data_dir).resolve()
        self.logs_dir = self.data_dir / "logs"
        self.chapters_dir = self.data_dir / "chapters"

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.chapters_dir.mkdir(parents=True, exist_ok=True)

        self.state_manager = StateManager(storage_dir=str(self.data_dir))
        self.state = self.state_manager.load_state()
        self.agents_factory = NarrativeAgents(self.state)
        self.tasks_factory = NarrativeTasks()

    def log_step(self, chapter: int, role: str, task_desc: str, output: str):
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

    def run_pre_production(self, chapter: int, master_plot: str) -> tuple[str, str]:
        """
        Director <-> Architect Loop.
        Returns: (Constraints, Approved Outline)
        """
        architect = self.agents_factory.architect()
        director = self.agents_factory.director()

        # Step 1: Architect sets initial constraints
        print("  [Pre-Production] Architect generating constraints...")
        task_constraints = self.tasks_factory.architect_task(
            architect, chapter, master_plot
        )
        crew = Crew(agents=[architect], tasks=[task_constraints], verbose=True)
        constraints = str(crew.kickoff())
        self.log_step(
            chapter, "Architect_Constraints", task_constraints.description, constraints
        )

        # Step 2: Director <-> Architect Loop
        outline = ""
        feedback = ""
        max_retries = 3

        for attempt in range(max_retries + 1):
            print(
                f"  [Pre-Production] Outline Generation Attempt {attempt + 1}/{max_retries + 1}"
            )

            # Director generates/updates outline
            task_outline = self.tasks_factory.director_task(
                director, constraints, chapter, master_plot, feedback
            )
            crew = Crew(agents=[director], tasks=[task_outline], verbose=True)
            outline = str(crew.kickoff())
            self.log_step(
                chapter,
                f"Director_Outline_{attempt + 1}",
                task_outline.description,
                outline,
            )

            # Architect Reviews
            print("  [Pre-Production] Architect Reviewing Outline...")
            task_review = self.tasks_factory.architect_review_task(
                architect, chapter, master_plot, constraints, outline
            )
            crew = Crew(agents=[architect], tasks=[task_review], verbose=True)
            review_result = str(crew.kickoff())
            self.log_step(
                chapter,
                f"Architect_Review_{attempt + 1}",
                task_review.description,
                review_result,
            )

            if "APPROVE" in review_result:
                print("  [Pre-Production] Outline APPROVED.")
                return constraints, outline
            else:
                print("  [Pre-Production] Outline REJECTED.")
                feedback = review_result  # Pass critique back to director

        print("  [Pre-Production] Max retries reached. Proceeding with last outline.")
        return constraints, outline

    def run_production(self, chapter: int, outline: str, constraints: str) -> str:
        """
        Writer generates Draft.
        Returns: Draft Text
        """
        writer = self.agents_factory.writer()
        logic_editor = self.agents_factory.logic_editor()

        draft = ""
        feedback = ""
        max_retries = 2

        for attempt in range(max_retries + 1):
            print(f"  [Production] Drafting Attempt {attempt + 1}/{max_retries + 1}")

            # Writer generates draft
            task_write = self.tasks_factory.writer_task(
                writer, outline, constraints, chapter, feedback
            )
            crew = Crew(agents=[writer], tasks=[task_write], verbose=True)
            draft = str(crew.kickoff())
            self.log_step(
                chapter, f"Writer_Draft_{attempt + 1}", task_write.description, draft
            )

            # Logic Editor Reviews
            print("  [Production] Logic Editor Reviewing...")
            task_logic = self.tasks_factory.logic_editor_task(
                logic_editor, draft, outline, constraints, chapter
            )
            crew = Crew(agents=[logic_editor], tasks=[task_logic], verbose=True)
            logic_result = str(crew.kickoff())
            self.log_step(
                chapter,
                f"LogicEditor_Review_{attempt + 1}",
                task_logic.description,
                logic_result,
            )

            if "APPROVE" in logic_result:
                print("  [Production] Draft Logic APPROVED.")
                return draft
            else:
                print("  [Production] Draft Logic REJECTED.")
                feedback = logic_result

        print("  [Production] Max retries reached. Proceeding with best effort.")
        return draft

    def run_post_production(self, chapter: int, draft: str) -> str:
        """
        StyleEditor polishes the text.
        Returns: Final Polished Text
        """
        style_editor = self.agents_factory.style_editor()

        print("  [Post-Production] Style Editor Polishing...")
        task_style = self.tasks_factory.style_editor_task(style_editor, draft, chapter)
        crew = Crew(agents=[style_editor], tasks=[task_style], verbose=True)
        final_text = str(crew.kickoff())
        self.log_step(chapter, "StyleEditor_Polish", task_style.description, final_text)

        return final_text

    def run_chapter_loop(self):
        # 0. Master Plot Loop
        master_plot_path = self.data_dir / "master_plot.txt"
        master_plot = ""

        if master_plot_path.exists():
            with open(master_plot_path, "r", encoding="utf-8") as f:
                master_plot = f.read()
        else:
            print("\n--- Generating Master Plot ---")
            director = self.agents_factory.director()
            architect = self.agents_factory.architect()

            feedback = ""
            max_retries = 3

            for attempt in range(max_retries + 1):
                print(
                    f"  [Master Plot] Generation Attempt {attempt + 1}/{max_retries + 1}"
                )
                task_mp = self.tasks_factory.master_plot_task(
                    director, self.total_chapters, feedback
                )
                crew_mp = Crew(agents=[director], tasks=[task_mp], verbose=True)
                master_plot = str(crew_mp.kickoff())
                self.log_step(
                    0,
                    f"Director_MasterPlot_Attempt_{attempt + 1}",
                    task_mp.description,
                    master_plot,
                )

                print("  [Master Plot] Architect Reviewing...")
                task_review = self.tasks_factory.master_plot_review_task(
                    architect, master_plot, self.total_chapters
                )
                crew_review = Crew(
                    agents=[architect], tasks=[task_review], verbose=True
                )
                review_result = str(crew_review.kickoff())
                self.log_step(
                    0,
                    f"Architect_MasterPlot_Review_{attempt + 1}",
                    task_review.description,
                    review_result,
                )

                if "APPROVE" in review_result:
                    print("  [Master Plot] APPROVED.")
                    break
                else:
                    print("  [Master Plot] REJECTED.")
                    feedback = review_result

            with open(master_plot_path, "w", encoding="utf-8") as f:
                f.write(master_plot)

        for chapter in range(1, self.total_chapters + 1):
            chapter_file = self.chapters_dir / f"chapter_{chapter}.md"
            if chapter_file.exists():
                print(f"Chapter {chapter} already exists. Skipping.")
                continue

            print(f"\n--- Initiating Chapter {chapter} ---")

            # Phase A: Pre-Production
            constraints, outline = self.run_pre_production(chapter, master_plot)

            # Phase B: Production (with Logic Gate)
            draft = self.run_production(chapter, outline, constraints)

            # Phase C: Post-Production (Style Polish)
            final_text = self.run_post_production(chapter, draft)

            # Save
            with open(chapter_file, "w", encoding="utf-8") as f:
                f.write(final_text)

            # Observer Update
            observer = self.agents_factory.observer()
            print("  [Observer] Updating State...")
            task_obs = self.tasks_factory.observer_task(observer, final_text, chapter)
            crew_obs = Crew(agents=[observer], tasks=[task_obs], verbose=True)
            obs_result = str(crew_obs.kickoff())
            self.log_step(chapter, "Observer_Update", task_obs.description, obs_result)

            # Save State
            self.state_manager.save_state(self.state, chapter_num=chapter)
            print(f"--- Chapter {chapter} Complete ---\n")

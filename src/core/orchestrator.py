import datetime
import re
from pathlib import Path
from typing import Type
from crewai import Crew
from src.core.manager import StateManager
from src.agents.roles import NarrativeAgents
from src.agents.tasks import NarrativeTasks
from pydantic import BaseModel
from src.core.models import MasterPlot, ChapterPlan, ReviewDecision, ReviewStatus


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
        self.master_plot_json_path = self.data_dir / "master_plot.json"
        self.master_plot_txt_path = self.data_dir / "master_plot.txt"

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

    def _extract_json_object(self, raw_text: str) -> str | None:
        text = raw_text.strip()
        fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
        if fenced:
            return fenced.group(1)

        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None
        return text[start : end + 1]

    def _parse_json_model(
        self, raw_text: str, model_cls: Type[BaseModel]
    ) -> BaseModel | None:
        payload = self._extract_json_object(raw_text)
        if payload is None:
            return None
        try:
            return model_cls.model_validate_json(payload)
        except Exception:
            return None

    def _parse_review_decision(self, raw_text: str) -> ReviewDecision:
        parsed = self._parse_json_model(raw_text, ReviewDecision)
        if isinstance(parsed, ReviewDecision):
            return parsed

        if "APPROVE" in raw_text:
            return ReviewDecision(status=ReviewStatus.APPROVE)

        return ReviewDecision(
            status=ReviewStatus.REJECT,
            feedback=raw_text.strip(),
            issues=[],
            required_fixes=[],
        )

    def _review_feedback(self, decision: ReviewDecision) -> str:
        if decision.feedback:
            return decision.feedback
        if decision.required_fixes:
            return "\n".join(f"- {fix}" for fix in decision.required_fixes)
        if decision.issues:
            return "\n".join(f"- {issue}" for issue in decision.issues)
        return "Please fix issues and resubmit."

    def _master_plot_from_legacy_text(self, text: str) -> MasterPlot:
        return MasterPlot(vision=text.strip(), arc="", theme="", chapters=[])

    def _load_master_plot(self) -> MasterPlot | None:
        if self.master_plot_json_path.exists():
            with open(self.master_plot_json_path, "r", encoding="utf-8") as f:
                parsed = self._parse_json_model(f.read(), MasterPlot)
                if isinstance(parsed, MasterPlot):
                    return parsed

        if self.master_plot_txt_path.exists():
            with open(self.master_plot_txt_path, "r", encoding="utf-8") as f:
                return self._master_plot_from_legacy_text(f.read())

        return None

    def _render_master_plot_text(self, master_plot: MasterPlot) -> str:
        lines = [
            f"Vision: {master_plot.vision}",
            "",
            f"Arc: {master_plot.arc}",
            "",
            f"Theme: {master_plot.theme}",
            "",
            "Chapter Summaries:",
        ]
        for chapter in master_plot.chapters:
            lines.append(
                f"- Chapter {chapter.chapter_number}: {chapter.title} | {chapter.summary}"
            )
        return "\n".join(lines).strip() + "\n"

    def run_pre_production(
        self, chapter: int, master_plot: MasterPlot
    ) -> tuple[str, ChapterPlan]:
        """
        Director <-> Architect Loop.
        Returns: (Constraints, Approved Outline)
        """
        architect = self.agents_factory.architect()
        director = self.agents_factory.director()

        # Step 1: Architect sets initial constraints
        print("  [Pre-Production] Architect generating constraints...")
        task_constraints = self.tasks_factory.architect_task(
            architect, chapter, master_plot.model_dump_json(indent=2)
        )
        crew = Crew(agents=[architect], tasks=[task_constraints], verbose=True)
        constraints = str(crew.kickoff())
        self.log_step(
            chapter, "Architect_Constraints", task_constraints.description, constraints
        )

        # Step 2: Director <-> Architect Loop
        outline = ChapterPlan(chapter_number=chapter)
        feedback = ""
        max_retries = 3

        for attempt in range(max_retries + 1):
            print(
                f"  [Pre-Production] Outline Generation Attempt {attempt + 1}/{max_retries + 1}"
            )

            # Director generates/updates outline
            task_outline = self.tasks_factory.director_task(
                director,
                constraints,
                chapter,
                master_plot.model_dump_json(indent=2),
                feedback,
            )
            crew = Crew(agents=[director], tasks=[task_outline], verbose=True)
            outline_raw = str(crew.kickoff())
            parsed_outline = self._parse_json_model(outline_raw, ChapterPlan)
            if not isinstance(parsed_outline, ChapterPlan):
                self.log_step(
                    chapter,
                    f"Director_Outline_{attempt + 1}",
                    task_outline.description,
                    outline_raw,
                )
                feedback = (
                    "The outline output was not valid JSON for ChapterPlan. "
                    "Return ONLY a valid JSON object following the schema."
                )
                continue

            outline = parsed_outline
            self.log_step(
                chapter,
                f"Director_Outline_{attempt + 1}",
                task_outline.description,
                outline.model_dump_json(indent=2),
            )

            # Architect Reviews
            print("  [Pre-Production] Architect Reviewing Outline...")
            task_review = self.tasks_factory.architect_review_task(
                architect,
                chapter,
                master_plot.model_dump_json(indent=2),
                constraints,
                outline.model_dump_json(indent=2),
            )
            crew = Crew(agents=[architect], tasks=[task_review], verbose=True)
            review_result = str(crew.kickoff())
            review_decision = self._parse_review_decision(review_result)
            self.log_step(
                chapter,
                f"Architect_Review_{attempt + 1}",
                task_review.description,
                review_result,
            )

            if review_decision.status == ReviewStatus.APPROVE:
                print("  [Pre-Production] Outline APPROVED.")
                return constraints, outline
            else:
                print("  [Pre-Production] Outline REJECTED.")
                feedback = self._review_feedback(review_decision)

        print("  [Pre-Production] Max retries reached. Proceeding with last outline.")
        return constraints, outline

    def run_production(
        self, chapter: int, outline: ChapterPlan, constraints: str
    ) -> str:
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
                writer,
                outline.model_dump_json(indent=2),
                constraints,
                chapter,
                feedback,
            )
            crew = Crew(agents=[writer], tasks=[task_write], verbose=True)
            draft = str(crew.kickoff())
            self.log_step(
                chapter, f"Writer_Draft_{attempt + 1}", task_write.description, draft
            )

            # Logic Editor Reviews
            print("  [Production] Logic Editor Reviewing...")
            task_logic = self.tasks_factory.logic_editor_task(
                logic_editor,
                draft,
                outline.model_dump_json(indent=2),
                constraints,
                chapter,
            )
            crew = Crew(agents=[logic_editor], tasks=[task_logic], verbose=True)
            logic_result = str(crew.kickoff())
            logic_decision = self._parse_review_decision(logic_result)
            self.log_step(
                chapter,
                f"LogicEditor_Review_{attempt + 1}",
                task_logic.description,
                logic_result,
            )

            if logic_decision.status == ReviewStatus.APPROVE:
                print("  [Production] Draft Logic APPROVED.")
                return draft
            else:
                print("  [Production] Draft Logic REJECTED.")
                feedback = self._review_feedback(logic_decision)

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
        master_plot = self._load_master_plot()

        if master_plot is not None:
            pass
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
                master_plot_raw = str(crew_mp.kickoff())
                parsed_master_plot = self._parse_json_model(master_plot_raw, MasterPlot)
                if not isinstance(parsed_master_plot, MasterPlot):
                    self.log_step(
                        0,
                        f"Director_MasterPlot_Attempt_{attempt + 1}",
                        task_mp.description,
                        master_plot_raw,
                    )
                    print("  [Master Plot] Invalid JSON format. Retrying...")
                    feedback = (
                        "The previous output was not valid MasterPlot JSON. "
                        "Return ONLY a valid JSON object that matches the schema."
                    )
                    continue

                master_plot = parsed_master_plot
                self.log_step(
                    0,
                    f"Director_MasterPlot_Attempt_{attempt + 1}",
                    task_mp.description,
                    master_plot.model_dump_json(indent=2),
                )

                print("  [Master Plot] Architect Reviewing...")
                task_review = self.tasks_factory.master_plot_review_task(
                    architect,
                    master_plot.model_dump_json(indent=2),
                    self.total_chapters,
                )
                crew_review = Crew(
                    agents=[architect], tasks=[task_review], verbose=True
                )
                review_result = str(crew_review.kickoff())
                review_decision = self._parse_review_decision(review_result)
                self.log_step(
                    0,
                    f"Architect_MasterPlot_Review_{attempt + 1}",
                    task_review.description,
                    review_result,
                )

                if review_decision.status == ReviewStatus.APPROVE:
                    print("  [Master Plot] APPROVED.")
                    break
                else:
                    print("  [Master Plot] REJECTED.")
                    feedback = self._review_feedback(review_decision)

            if master_plot is None:
                raise RuntimeError("Failed to generate valid master plot JSON.")

            with open(self.master_plot_json_path, "w", encoding="utf-8") as f:
                f.write(master_plot.model_dump_json(indent=2))
            with open(self.master_plot_txt_path, "w", encoding="utf-8") as f:
                f.write(self._render_master_plot_text(master_plot))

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

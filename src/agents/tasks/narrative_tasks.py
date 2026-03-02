from crewai import Task
from src.core.prompts import engine


class NarrativeTasks:
    def master_plot_task(self, agent, total_chapters: int, feedback: str = ""):
        context = {"total_chapters": total_chapters, "feedback": feedback}
        description = engine.render("tasks/master_plot.j2", context)

        return Task(
            description=description,
            expected_output=(
                "A valid JSON object for MasterPlot with fields: "
                "vision, arc, theme, chapters[]."
            ),
            agent=agent,
        )

    def master_plot_review_task(self, agent, master_plot: str, total_chapters: int):
        description = engine.render(
            "tasks/architect_master_plot_review.j2",
            {"master_plot": master_plot, "total_chapters": total_chapters},
        )
        return Task(
            description=description,
            expected_output=(
                "A valid JSON object for review decision with status "
                "('APPROVE' or 'REJECT'), feedback, issues, required_fixes."
            ),
            agent=agent,
        )

    def architect_task(self, agent, chapter_number: int, master_plot: str):
        description = engine.render(
            "tasks/architect.j2",
            {"chapter_number": chapter_number, "master_plot": master_plot},
        )
        return Task(
            description=description,
            expected_output=(
                "A valid JSON object containing chapter constraints and required "
                "foreshadowing/continuity checks."
            ),
            agent=agent,
        )

    def architect_review_task(
        self,
        agent,
        chapter_number: int,
        master_plot: str,
        constraints: str,
        outline: str,
    ):
        description = engine.render(
            "tasks/architect_review.j2",
            {
                "chapter_number": chapter_number,
                "master_plot": master_plot,
                "constraints": constraints,
                "outline": outline,
            },
        )
        return Task(
            description=description,
            expected_output=(
                "A valid JSON object for review decision with status "
                "('APPROVE' or 'REJECT'), feedback, issues, required_fixes."
            ),
            agent=agent,
        )

    def director_task(
        self,
        agent,
        constraints: str,
        chapter_number: int,
        master_plot: str,
        feedback: str = "",
    ):
        description = engine.render(
            "tasks/director.j2",
            {
                "constraints": constraints,
                "chapter_number": chapter_number,
                "master_plot": master_plot,
                "feedback": feedback,
            },
        )
        return Task(
            description=description,
            expected_output=(
                "A valid JSON object for ChapterPlan with fields: chapter_number, "
                "title, summary, goal, conflict, turning_point, scenes[]."
            ),
            agent=agent,
        )

    def writer_task(
        self,
        agent,
        outline: str,
        constraints: str,
        chapter_number: int,
        feedback: str = "",
    ):
        context = {
            "outline": outline,
            "constraints": constraints,
            "chapter_number": chapter_number,
            "feedback": feedback,
        }
        description = engine.render("tasks/writer.j2", context)

        return Task(
            description=description,
            expected_output=f"The full text of Chapter {chapter_number}.",
            agent=agent,
        )

    def logic_editor_task(
        self, agent, draft: str, outline: str, constraints: str, chapter_number: int
    ):
        description = engine.render(
            "tasks/logic_editor.j2",
            {
                "draft": draft,
                "outline": outline,
                "constraints": constraints,
                "chapter_number": chapter_number,
            },
        )
        return Task(
            description=description,
            expected_output=(
                "A valid JSON object for review decision with status "
                "('APPROVE' or 'REJECT'), feedback, issues, required_fixes."
            ),
            agent=agent,
        )

    def style_editor_task(self, agent, draft: str, chapter_number: int):
        description = engine.render(
            "tasks/style_editor.j2",
            {"draft": draft, "chapter_number": chapter_number},
        )
        return Task(
            description=description,
            expected_output="The final polished chapter text.",
            agent=agent,
        )

    def observer_task(self, agent, chapter_text: str, chapter_number: int):
        description = engine.render(
            "tasks/observer.j2",
            {"chapter_text": chapter_text, "chapter_number": chapter_number},
        )
        return Task(
            description=description,
            expected_output="A summary of state updates performed.",
            agent=agent,
        )

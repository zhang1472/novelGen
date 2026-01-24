from crewai import Task
from src.core.prompts import engine


class NarrativeTasks:
    def master_plot_task(self, agent, total_chapters: int):
        description = engine.render(
            "tasks/master_plot.j2", {"total_chapters": total_chapters}
        )
        return Task(
            description=description,
            expected_output="A comprehensive master plot outline covering all chapters.",
            agent=agent,
        )

    def architect_task(self, agent, chapter_number: int, master_plot: str):
        description = engine.render(
            "tasks/architect.j2",
            {"chapter_number": chapter_number, "master_plot": master_plot},
        )
        return Task(
            description=description,
            expected_output="A list of narrative constraints and consistency requirements.",
            agent=agent,
        )

    def director_task(
        self, agent, constraints: str, chapter_number: int, master_plot: str
    ):
        description = engine.render(
            "tasks/director.j2",
            {
                "constraints": constraints,
                "chapter_number": chapter_number,
                "master_plot": master_plot,
            },
        )
        return Task(
            description=description,
            expected_output="A detailed chapter outline.",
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
        }
        if feedback:
            context["feedback"] = feedback
            # We should probably have a separate template for rewrite, but for now we'll append feedback
            description = (
                engine.render("tasks/writer.j2", context)
                + f"\n\nPREVIOUS FEEDBACK: {feedback}"
            )
        else:
            description = engine.render("tasks/writer.j2", context)

        return Task(
            description=description,
            expected_output=f"The full text of Chapter {chapter_number}.",
            agent=agent,
        )

    def editor_task(
        self, agent, draft: str, outline: str, constraints: str, chapter_number: int
    ):
        description = engine.render(
            "tasks/editor.j2",
            {
                "draft": draft,
                "outline": outline,
                "constraints": constraints,
                "chapter_number": chapter_number,
            },
        )
        return Task(
            description=description,
            expected_output="Either 'APPROVE' or a detailed list of required changes.",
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

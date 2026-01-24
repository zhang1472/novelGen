from crewai import Task


class NarrativeTasks:
    def master_plot_task(self, agent, total_chapters: int):
        return Task(
            description=f"Create a comprehensive master plot for a {total_chapters}-chapter novella. Define the major conflict, character arcs, and key milestones for each chapter. Ensure a satisfying resolution in the final chapter.",
            expected_output="A comprehensive master plot outline covering all chapters.",
            agent=agent,
        )

    def architect_task(self, agent, chapter_number: int, master_plot: str):
        return Task(
            description=f"Analyze the current global state and the Master Plot for Chapter {chapter_number}. Master Plot context: {master_plot}. Identify active Chekhov's guns, character relationship scores, and the current timeline. Output a list of logical constraints and required foreshadowing elements for this chapter.",
            expected_output="A list of narrative constraints and consistency requirements.",
            agent=agent,
        )

    def director_task(
        self, agent, constraints: str, chapter_number: int, master_plot: str
    ):
        return Task(
            description=f"Based on the Master Plot ({master_plot}) and the following constraints ({constraints}), create a detailed, scene-by-scene outline for Chapter {chapter_number}. Ensure the narrative arc progresses and emotional beats are planned.",
            expected_output="A detailed chapter outline.",
            agent=agent,
        )

    def writer_task(self, agent, outline: str, constraints: str, chapter_number: int):
        return Task(
            description=f"Write the full, descriptive prose for Chapter {chapter_number} using this outline: {outline}. Adhere strictly to these constraints: {constraints}. Be verbose and evocative. Aim for at least 1,000 words. Focus on sensory details and internal character thoughts to add depth and length.",
            expected_output=f"The full text of Chapter {chapter_number}.",
            agent=agent,
        )

    def observer_task(self, agent, chapter_text: str, chapter_number: int):
        return Task(
            description=f"Analyze the text of Chapter {chapter_number}: {chapter_text}. Identify any changes in character relationships (deltas), any foreshadowing items introduced or resolved, and any advance in story time. Use your tools to update the global state accordingly.",
            expected_output="A summary of state updates performed.",
            agent=agent,
        )

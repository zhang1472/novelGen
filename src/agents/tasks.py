from crewai import Task
from src.agents.definitions import NarrativeAgents

class NarrativeTasks:
    def architect_task(self, agent, chapter_number: int):
        return Task(
            description=f"Analyze the current global state for Chapter {chapter_number}. Identify active Chekhov's guns, character relationship scores, and the current timeline. Output a list of logical constraints and required foreshadowing elements for this chapter.",
            expected_output="A list of narrative constraints and consistency requirements.",
            agent=agent
        )

    def director_task(self, agent, constraints: str, chapter_number: int):
        return Task(
            description=f"Based on the following constraints: {constraints}, create a detailed outline for Chapter {chapter_number}. Ensure the narrative arc progresses and emotional beats are planned.",
            expected_output="A detailed chapter outline.",
            agent=agent
        )

    def writer_task(self, agent, outline: str, constraints: str, chapter_number: int):
        return Task(
            description=f"Write the full prose for Chapter {chapter_number} using this outline: {outline}. Adhere strictly to these constraints: {constraints}. Aim for approximately 2000 words (for the demo, a shorter version is acceptable, but ensure quality).",
            expected_output=f"The full text of Chapter {chapter_number}.",
            agent=agent
        )

    def observer_task(self, agent, chapter_text: str, chapter_number: int):
        return Task(
            description=f"Analyze the text of Chapter {chapter_number}: {chapter_text}. Identify any changes in character relationships (deltas), any foreshadowing items introduced or resolved, and any advance in story time. Use your tools to update the global state accordingly.",
            expected_output="A summary of state updates performed.",
            agent=agent
        )

# Design: C2-MANS Architecture

## Overview
The C2-MANS (Chrono-Causal Multi-Agent Narrative System) uses a "Neuro-Symbolic" approach where LLM text generation is constrained by structured state management. This prevents hallucinations and ensures narrative consistency across a 10,000-word novella.

## Core Components

### 1. Neuro-Symbolic Layer (State Management)
*   **Purpose**: To maintain the "ground truth" of the story world.
*   **Models**:
    *   `ChekhovRegister`: Tracks foreshadowing items (Setup/Payoff).
    *   `TimeLedger`: Separates "Story Time" (chronological events) from "Discourse Time" (narrative order).
    *   `RelationshipGraph`: Tracks character sentiments and interactions.
*   **Persistence**: JSON serialization for saving/loading state between chapters.

### 2. Agent System (The Crew)
*   **Framework**: CrewAI
*   **Roles**:
    *   **Director**: Manages the narrative arc and pacing.
    *   **Architect**: Enforces logic constraints and acts as a gatekeeper.
    *   **Writer**: Generates the actual narrative text.
    *   **Observer (Simulator)**: Extracts state updates from the generated text to feedback into the system.

### 3. Iterative Generation Loop
*   **Process**:
    1.  **Architect** scans Register -> outputs Constraints.
    2.  **Director** takes Constraints -> outputs Outline.
    3.  **Writer** takes Outline -> outputs Chapter Text.
    4.  **Observer** reads Text -> updates State Models.
    5.  State & Text are saved to disk.

## Implementation Details
*   **Language**: Python
*   **Key Libraries**: `crewai`, `langchain`, `pydantic`.
*   **Testing**: `pytest` for unit and integration testing.

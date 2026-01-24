# Proposal: Implement C2-MANS Phase 1 (Foundation & Refinement)

## Why
The current system (Phase 0) uses hardcoded strings and basic data models. Phase 1 introduces a flexible template engine (Jinja2), model routing for cost/quality optimization, and advanced narrative assets (WorldBible, character profiles) to improve narrative quality and consistency.

## What Changes
- **Infrastructure**: Implement Jinja2 template engine for prompts.
- **Configuration**: Redesign `config.yaml` for role-based model routing.
- **Data Modeling**: Add `WorldBible` for immutable facts and `CharacterProfile` with Big Five traits and voice patterns.
- **Agents**: Add `Editor` agent for a quality feedback loop.
- **Narrative Engine**: Migrate to Jinja2 prompts with few-shot injection and negative constraints.
- **State**: Implement state snapshots/history for long-term consistency.

## Impact
- `src/core/models`: New models for Characters and World assets.
- `src/core/manager`: State versioning logic.
- `src/agents`: Editor agent and Jinja2 integration.
- `prompts/`: New directory for template management.

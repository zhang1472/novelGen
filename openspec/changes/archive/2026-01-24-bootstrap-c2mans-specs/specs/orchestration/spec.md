# Chapter Loop Orchestration

## ADDED Requirements

### Requirement: Iterative Generation Loop
The system MUST implement a sequential loop to generate chapters using the defined agents.

#### Scenario: Full Cycle Execution
- **Given** the initial state and agents
- **When** the generation loop runs for a chapter
- **Then** the Architect, Director, Writer, and Observer agents MUST be invoked in sequence
- **And** the state MUST be updated and saved after the cycle

#### Scenario: Constraint Enforcement
- **Given** a constraint set by the Architect (e.g., "Hero cannot fly")
- **When** the Writer generates text
- **Then** the output MUST NOT violate this constraint

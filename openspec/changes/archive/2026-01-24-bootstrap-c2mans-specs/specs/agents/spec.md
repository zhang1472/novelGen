# Agent Definition & Tooling

## ADDED Requirements

### Requirement: Core Agent Roles
The system MUST implement four distinct CrewAI agents: Director, Architect, Writer, and Observer.

#### Scenario: Director Agent
- **Given** a set of constraints and a master plot
- **When** the Director is invoked
- **Then** it MUST produce a narrative outline that respects both

#### Scenario: Architect Agent
- **Given** the current narrative state
- **When** the Architect is invoked
- **Then** it MUST output logical constraints for the next chapter

#### Scenario: Writer Agent
- **Given** an outline and constraints
- **When** the Writer is invoked
- **Then** it MUST generate high-quality prose following the instructions

#### Scenario: Observer Agent
- **Given** generated chapter text
- **When** the Observer is invoked
- **Then** it MUST extract and update the global state via provided tools

### Requirement: State Management Tools
The system MUST provide tools for agents to read from and write to the `GlobalState`.

#### Scenario: Register Tool Usage
- **Given** an agent needs to access the `ChekhovRegister`
- **When** it calls `read_chekhov_register`
- **Then** it receives the current list of items

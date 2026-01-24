# Infrastructure & Data Modeling

## ADDED Requirements

### Requirement: Structured State Models
The system MUST implement Pydantic models to strictly structure the narrative state, preventing hallucinations.

#### Scenario: Chekhov Register Tracking
- **Given** a foreshadowing item (Chekhov's Gun) is introduced
- **When** the state is saved
- **Then** the `ChekhovRegister` MUST contain the item with status `OPEN`

#### Scenario: Time Ledger Tracking
- **Given** narrative events occur
- **When** the state is updated
- **Then** the `TimeLedger` MUST distinguish between "Story Time" (chronological) and "Discourse Time" (narrative order)

#### Scenario: Relationship Graph
- **Given** character interactions
- **When** the state is updated
- **Then** the `RelationshipGraph` MUST track sentiment or connection changes

### Requirement: State Persistence
The system MUST support JSON serialization and deserialization of the entire `GlobalState`.

#### Scenario: Save and Load Consistency
- **Given** a `GlobalState` object
- **When** it is saved to disk via `StateManager` and then reloaded
- **Then** the loaded object MUST be identical to the original

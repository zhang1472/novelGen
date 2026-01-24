# Integration Testing

## ADDED Requirements

### Requirement: Full Loop Verification
The system MUST be verifiable through an integration test simulating multiple chapters.

#### Scenario: Multi-Chapter Persistence
- **Given** the system runs for 2 consecutive chapters
- **When** the second chapter is generated
- **Then** it MUST have access to state created in the first chapter
- **And** the process MUST complete without unhandled exceptions

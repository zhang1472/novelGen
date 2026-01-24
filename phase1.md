### **Phase 1.1: Infrastructure & Configuration (The Foundation)**

_Goal: Decouple prompt logic from code and establish the multi-model routing system._

- **Prompt Template Engine:**
  - [ ] **Jinja2 and DSPY Implementation:** Replace f-strings/string concatenation with a Jinja2 loader system or DSPY.
  - [ ] **Directory Restructuring:** Create `prompts/system/` (Personas) and `prompts/tasks/` (Instructions) for hot-swappable configuration.
- **Model Routing Architecture:**
  - [ ] **Refactor `config.yaml`:** Redesign schema to support specific model assignment per Agent role/Task.
  - [ ] **Target Configuration:**
    - `Architect/Director` → Reasoning Model (e.g., o1, DeepSeek-R1).
    - `Writer` → Creative Model (e.g., Claude 3.5 Sonnet).
    - `Observer` → Fast Model (e.g., GPT-4o-mini).

### **Phase 1.2: Advanced Data Modeling (The Context)**

_Goal: Define the complex data structures required for the agents to understand characters, the world, and objects before they start writing._

- **Global Narrative Assets:**
  - [ ] **WorldBible Module:** Create a singleton/module for immutable facts (Magic rules, Geography, Timelines) to prevent hallucinations.
- **Deep Character Modeling:**
  - [ ] **Extend `State` with `CharacterProfile`:**
    - Define Pydantic models for `Traits` (Big Five), `Voice` (Speech patterns), and `HiddenAgenda`.
    - Implement `DynamicRelations` to track "current sentiment" summaries rather than just integer scores.
- **Advanced Object Management:**
  - [ ] **Entity Lifecycle:** Implement state tags for objects (e.g., `Status: Broken/Lost`).
  - [ ] **Object Permanence:** Add logic to distinguish "Short-term props" vs. "Long-term items" (Chekhov's guns).

### **Phase 1.3: Narrative Engine Refinement (The Stylist)**

_Goal: Utilize the new infrastructure (1.1) and data models (1.2) to upgrade the prose generation logic._

- **Prompt Engineering 2.0:**
  - [ ] **Migrate to Jinja2:** Port existing `tasks/narrative_tasks.py` prompts to the new template system.
  - [ ] **Few-Shot Injection:** Inject 3-5 high-quality "Show, Don't Tell" excerpts into the prompt context.
  - [ ] **Negative Constraints:** Strictly forbid meta-commentary, code blocks, and summary-style narration.
  - [ ] **StyleGuide Injection:** specific sensory details instructions (sight, smell, sound) dynamically loaded from the `StyleGuide`.

### **Phase 1.4: The Editor Agent (The Quality Gate)**

_Goal: Implement the feedback loop. This requires the Writer (1.3) to be functioning so the Editor has something to review._

- **Editor Agent Setup:**
  - [ ] **Pipeline Integration:** Insert `Editor` agent post-Writer and pre-Observer.
  - [ ] **Review Logic:** Implement structured review criteria:
    - _Cliché Detector_ (Anti-trope).
    - _Consistency Check_ (Compare vs. `Architect` outline).
    - _Style Polish_ (Purple prose detection).
- **Refinement Loop:**
  - [ ] **Feedback Mechanism:** Implement the logic where if `Editor` rejects, it generates a **Structured JSON** payload of changes.
  - [ ] **Retry Logic:** Update the `Writer` to accept "Correction Prompts" (Max retries: 2).

### **Phase 1.5: State Versioning & History (The Time Machine)**

_Goal: Ensure long-term consistency. This is the final layer to manage the complexity of a growing story._

- **State History:**
  - [ ] **Data Structure:** Implement a rolling log/linked list of state snapshots per chapter.
  - [ ] **Optimization:** Ensure current state points to the last updated history node for O(1) access.
- **Context Retrieval:**
  - [ ] **Query Logic:** Allow Agents to query historical states (e.g., "Get relation score from Chapter 3").
  - [ ] **Consistency Check:** Connect this retrieval system to the `Editor` to validate long-term facts.

---

### **Recommended Sprint Execution Order**

1.  **Sprint A (Phase 1.1 + 1.2):** You cannot write good prompts (1.3) until you know what data fields (1.2) are available, and you cannot easily iterate on prompts without the template engine (1.1).
2.  **Sprint B (Phase 1.3 + 1.4):** Once data and config are ready, focus purely on the generation quality (Writer) and the validation (Editor).
3.  **Sprint C (Phase 1.5):** This is an optimization and stability step. It can be added once the core loop (Write -> Edit -> Approve) is working.

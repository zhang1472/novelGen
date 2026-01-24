# NovelApp 项目开发规划

## 1. 项目管理与基础设施 (Project Management & Infra)

### 📅 总体规划 (Plan)

- [x] **NOVELAPP:** 草案规划 (Plan for draft)
- [x] **NOVELAPP:** Phase 1 计划 (Phase 1 plan)
- [ ] **NOVELAPP:** Phase 2 计划 (Phase 2 plan)

### 🏗️ 架构层级 (Hierarchy)

- [x] **基础框架:** Langchain, Crewai, Pydantic
- [x] **项目结构布局 (Project layout)**

### 🔧 运维与工具 (DevOps)

- [x] **基础 CI 设置:** uv, pre-commit, ruff
- [x] **基础单元测试:** pytest
- [ ] **Github CI 集成:**
  - [ ] Jules
  - [ ] Copilot
  - [ ] Webhook

---

## 2. Phase 0: 基础架构 (Foundation)

**状态：已完成 (Completed)**

### 核心模块实现

- [x] **状态设计 (State Design - Neuro-Symbolic Layer):**
  - `ChekhovRegister`: 伏笔追踪（开启/解决），确保叙事回报。
  - `TimeLedger`: 分离“故事时间”（Story Time）与“叙述时间”（Discourse Time）。
  - `RelationshipGraph`: 追踪角色情感分数的邻接矩阵。
- [x] **Agent 角色定义 (The Crew):**
  - **Architect (架构师):** “守门人”，确保逻辑一致性和约束。
  - **Director (导演):** 管理叙事节奏、情感节拍和场景大纲。
  - **Writer (作家):** 严格遵循约束和大纲生成描述性散文。
  - **Observer (观察者):** 从生成的文本中提取状态更新（时间、物品、关系）。
- [x] **工作流引擎 (WORKFLOW_ENGINE):**
  - `IterativeGenerationLoop`: 实现了循环依赖链：State -> Architect -> Director -> Writer -> Observer -> State Update。
- [x] **模块化:** 完成 `core/models/`, `agents/tools/`, `agents/roles/` 的拆分。
- [x] **状态管理:** 实现了健壮的 `StateManager`，支持 `data_dir` 注入以便于隔离集成测试。
- [x] **配置管理:** 通过 `config.yaml` 实现可配置的 LLM 选择。

---

## 3. Phase 0 复盘与分析 (Retrospective)

### ⚠️ 存在的问题 (Issues)

**优点:**

- **词汇丰富，描写细腻:** 环境描写（如“kaleidoscope of morning bustle”）氛围感强。
- **结构工整:** 每一章起承转合逻辑通顺（激励事件 -> 导师 -> 对抗 -> 归来）。
- **语法完美:** 英语表达地道，无语法错误。

**缺点:**

- **AI 味重:**
  - **辞藻堆砌:** 过度使用华丽词汇。
  - **“讲述”多于“展示” (Tell, Don't Show):** 直接告诉读者角色感受（如 "Alex felt a camaraderie bloom"），而非通过动作或对话表现。
  - **结局极其老套 (Scooby-Doo Ending):** 强行升华主题（“真正的宝藏是友谊”），缺乏实质性冲突和反转。
  - **反派脸谱化:** James 的动机单薄，为了坏而坏。
- **故障残留 (Hallucinations/Artifacts):**
  - **Chapter 7 事故:** AI 将思考过程（"The relationship dynamics reflect... I will now write..."）和正文一起输出，且正文被包含在代码块中。

### 🔍 原因分析 (Possible Causes)

1.  **Prompt 设计问题:** 未强制执行“Show, Don't Show”原则，导致辞藻堆砌和直接叙述；未限制陈词滥调（Tropes）。
2.  **模型单一:** 全程仅使用 GPT-4o，未利用不同模型的特性（如推理模型 vs 创意模型）。
3.  **工作流缺陷:** 缺乏“人设生成”、“大纲检测”、“章节衔接检测”以及“润色/语言精炼”的环节。

### 💡 拟定解决方案 (Proposed Solution)

- **Prompt 升级:** 支持模板导入，设计 System Prompt，分离 Agent Prompt 模板以提升扩展性。
- **引入 Verifier (验证环):** 添加验证器和验证循环，检查大纲效果、章节衔接、语言质量及指令遵循度。
- **高级 State 设计:** 增加人物属性（健康、性格）和关系状态的详细存储。
- **State 版本控制:** 记录 State 历史，赋予 AI “查阅历史”的能力以提升一致性。

---

## 4. Phase 1: 叙事稳定性与质量保证 (Narrative Stability & QA)

**目标：解决 Phase 0 的质量问题，提升文学性与逻辑一致性。**

### 🎨 Prompt 工程 2.0 (The Stylist)

- [ ] **任务重构:** 优化 `tasks/narrative_tasks.py` 以提升散文质量。
- [ ] **Few-Shot Prompting (少样本提示):** 在上下文中注入 3-5 个高质量的“Show, Don't Tell”写作范例。
- [ ] **负面约束 (Negative Constraints):** 严格禁止 Meta-commentary（元评论）、代码块输出和“总结式”叙述。
- [ ] **风格指南注入 (StyleGuide):** 强制要求具体的感官细节（视觉、嗅觉、听觉），替代抽象的情感标签。

### 🛠️ Prompt 模板引擎 (Infrastructure)

- [ ] **Jinja2, dspy集成:** 将 Prompt 逻辑与 Python 代码解耦。
- [ ] **目录重构:** 创建 `prompts/system/` (人设) 和 `prompts/tasks/` (指令)，实现热插拔配置。

### 🧠 模型路由架构 (The Brains)

- [ ] **配置重构:** 修改 `config.yaml`，支持为每个 Agent 角色分配特定的模型。
- [ ] **目标配置策略:**
  - `Architect/Director` -> **推理模型** (e.g., o1, DeepSeek-R1): 负责逻辑一致性和反套路情节设计。
  - `Writer` -> **创意模型** (e.g., Claude 3.5 Sonnet): 负责高质量文学创作。
  - `Observer` -> **快速模型** (e.g., GPT-4o-mini): 负责数据提取。

### 🕵️‍♂️ 新角色：编辑 (The Editor - Quality Gate)

- [ ] **角色实现:** 在 _Writer 之后_ 且 _Observer 之前_ 运行 `Editor` Agent。
- [ ] **结构化审查标准 (Criteria):**
  - **Cliché Detector:** 标记“Scooby-Doo 结局”或“友谊力量”等陈词滥调。
  - **Consistency Check:** 验证是否偏离 `Architect` 的大纲。
  - **Style Polish:** 识别重复措辞或“紫色散文”（辞藻堆砌）。
- [ ] **反馈循环 (Refinement Loop):** 如果 `Editor` 拒绝，将 **结构化反馈 (JSON)** 传回 `Writer` 进行针对性重写（默认最大重试次数：2）。

### 🎭 深度角色建模 (Deep Character Modeling)

- [ ] **扩展 State:** 在 `State` 中增加详细的 `CharacterProfile`：
  - `Traits`: 大五人格指标。
  - `Voice`: 独特的说话模式/口头禅。
  - `HiddenAgenda`: 秘密动机（对增加反派深度至关重要）。
  - `DynamicRelations`: 不仅仅是分数，而是“当前情感”摘要（例如“怀疑但需要帮助”）。

### 📦 高级对象与状态管理 (Advanced Object & State)

- [ ] **实体生命周期管理:** 对对象（角色、道具、环境）进行分类并打上状态标签（如 `Status: Broken/Lost`）。
- [ ] **物体恒常性追踪:** 区分“短期道具”（咖啡杯）和“长期物品”（切契诃夫之枪），优化上下文记忆。

### ⏳ 状态版本控制 (Time Machine)

- [ ] **StateHistory 实现:** 为每一章建立滚动日志/链表形式的状态快照。（State 应指向最后更新的历史以便快速查找）。
- [ ] **上下文检索策略:** 允许 Agent 查询历史状态（例如“检索第3章的关系分数”），确保长期一致性。

### 🌍 全局叙事资产 (Global Narrative Assets)

- [ ] **世界圣经 (WorldBible) 模块:** 存储不可变事实（魔法规则、地理、时间线），作为“真相源” (Source of Truth) 以防止幻觉。

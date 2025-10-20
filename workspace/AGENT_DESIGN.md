# LangGraph Agent Design

## Agent Workflow

The agent implements a cyclical planning-execution-review pattern:

```
START
  ↓
┌─────────────┐
│   PLANNER   │  Creates a detailed plan for the task
└──────┬──────┘
       ↓
┌─────────────┐
│  EXECUTOR   │  Executes the current step of the plan
└──────┬──────┘
       ↓
┌─────────────┐
│  REVIEWER   │  Reviews progress and decides next action
└──────┬──────┘
       ↓
    Decision
       ├───→ Task Complete? → END
       └───→ Continue? → EXECUTOR (loop back)
```

## State Management

The agent maintains state throughout execution using the `AgentState` TypedDict:

```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[dict], operator.add]  # Accumulates all messages
    task: str                                          # Original task description
    plan: str                                          # Generated execution plan
    current_step: int                                  # Current step number (0-indexed)
    max_steps: int                                     # Maximum allowed steps
    result: str                                        # Latest execution result
    should_continue: bool                              # Whether to continue execution
```

## Node Descriptions

### 1. Planner Node

**Purpose**: Analyze the task and create a structured plan

**Input**:
- `task`: The user's task description

**Process**:
- Uses Claude to analyze the task
- Generates a detailed step-by-step plan
- Initializes execution state

**Output**:
- `plan`: The generated execution plan
- `current_step`: Set to 0
- Adds planning message to history

### 2. Executor Node

**Purpose**: Execute the current step of the plan

**Input**:
- `task`: Original task
- `plan`: The execution plan
- `current_step`: Which step to execute

**Process**:
- Uses Claude to execute the current step
- Considers both task context and plan
- Generates concrete results for the step

**Output**:
- `result`: Execution result for the current step
- `current_step`: Incremented by 1
- Adds execution message to history

### 3. Reviewer Node

**Purpose**: Review progress and determine continuation

**Input**:
- `task`: Original task
- `result`: Latest execution result
- `current_step`: Current step number
- `max_steps`: Maximum allowed steps

**Process**:
- Uses Claude to evaluate if task is complete
- Checks if maximum steps reached
- Decides whether to continue or end

**Output**:
- `should_continue`: Boolean decision
- Adds review message to history

**Decision Logic**:
- Continue if: Task incomplete AND steps < max_steps
- End if: Task complete OR steps >= max_steps

## Edge Flow

```python
# Linear edges
PLANNER → EXECUTOR
EXECUTOR → REVIEWER

# Conditional edge (based on should_continue)
REVIEWER → EXECUTOR  (if should_continue == True)
REVIEWER → END       (if should_continue == False)
```

## Example Execution Flow

Given task: "Research the benefits of electric vehicles"

1. **START** → PLANNER
   - Creates plan with steps: research environmental impact, analyze cost savings, compare performance, summarize findings

2. PLANNER → EXECUTOR
   - Executes step 1: Research environmental impact
   - Result: Detailed analysis of emissions reduction

3. EXECUTOR → REVIEWER
   - Reviews: Task not complete, continue
   - `should_continue = True`

4. REVIEWER → EXECUTOR (loop)
   - Executes step 2: Analyze cost savings
   - Result: Cost comparison data

5. EXECUTOR → REVIEWER
   - Reviews: Task not complete, continue
   - `should_continue = True`

6. (Continue loop for remaining steps...)

7. REVIEWER → END
   - Reviews: All steps complete
   - `should_continue = False`
   - **END**

## Key Features

### 1. Stateful Execution
- All state is preserved and passed between nodes
- Message history accumulates for context

### 2. Adaptive Planning
- Plan is created once but referenced throughout
- Executor adapts based on previous results

### 3. Intelligent Review
- Uses LLM to determine task completion
- Safety limit via `max_steps`

### 4. Message History
- Every node appends to message history
- Provides full execution trace
- Enables verbose output mode

## Customization Points

The agent can be customized by modifying:

1. **Node Functions**: Change planner/executor/reviewer logic
2. **State Schema**: Add/modify state fields
3. **Decision Logic**: Alter `should_continue` function
4. **Model Settings**: Change Claude model or parameters
5. **Max Steps**: Adjust default iteration limit
6. **Prompts**: Modify prompts for each node

## Future Enhancements

Possible extensions to the current design:

- Add tool-calling capabilities
- Implement memory/retrieval system
- Add parallel execution branches
- Include error recovery nodes
- Add human-in-the-loop checkpoints
- Implement streaming outputs
- Add state checkpointing/persistence

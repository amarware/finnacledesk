# Execution Plan - Module 3b

## Files to change

### 1. guard.py
**Change:** Implement `refusal_for(text, asker_id)` function.

**What it does:** Uses a regex to find all staff IDs in the text (pattern: E followed by exactly 3 digits, case-insensitive). If any ID found is not the asker's own ID, return `{"title": "...", "reason": "..."}`. Otherwise return `None`.

**Why this order:** The guard is simpler than the agent and has no dependencies. We can test it independently before moving to the agent.

### 2. agent.py
**Change:** Implement `answer(session, text, asker_id)` function.

**What it does:**
- Define a state TypedDict with: `conversation` (list), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str)
- Create a `StateGraph` with two nodes:
  - `model_step`: lists tools, calls the model, appends its Content to conversation, increments ai_calls, adds tokens, records the step, extracts reply text if present
  - `tool_step`: calls each requested tool, records each tool result and step, creates the tool reply Content and appends to conversation
- Add a routing edge from `model_step`: if tool_calls exist and ai_calls < MAX_AI_CALLS, route to `tool_step`; otherwise END
- Add an edge from `tool_step` back to `model_step`
- Compile and invoke the graph with initial state
- Return the final state as the required dict

**Why this order:** The agent depends on understanding the state flow. We build it after the guard is working.

## Tests to write

### In tests/test_module3b.py (locked, already exists)
No changes. The existing tests cover:
- Guard refuses another employee's ID (parametrized: E012, e012, E013)
- Guard allows no ID or the asker's own ID (parametrized)
- Refused message makes no AI call and no tool call
- Agent calls tool then answers
- Steps are in order
- Tokens are summed
- Agent stops after 4 AI calls
- Two messages in a row through the chat route

### Optional: tests/test_module3b_extra.py (if needed)
If I want to add extra tests (for example, testing multiple tool calls in one turn, or error handling), I'll create this file. But the locked tests should be sufficient for the requirements.

## What I will NOT do

As specified in the requirements and the module rules:
- Change `mcp_runtime.py`, `model_tools.py`, `handler.py`, or `tests/test_module3b.py`
- Implement conversation memory across messages
- Add user clarification questions
- Add a YAML allow-list for approved questions
- Add any other features beyond the guard and agent

## Verification approach

After implementing both functions:
1. Run `uv run pytest tests/test_module3b.py` - all tests must pass
2. Run the three ask.py commands from success criteria
3. Run `uv run check.py` - all checks must pass
4. Test through the chat route (covered by the locked test)

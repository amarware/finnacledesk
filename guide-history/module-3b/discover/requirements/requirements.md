# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses a tool-calling loop: the model decides which tool to call, the desk calls it through the MCP server, and the model answers from the tool results. Add a guard that refuses questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Privacy guard (guard.py)
**What:** The function `refusal_for(text, asker_id)` detects staff IDs in the message text. If the message mentions a staff ID other than the asker's own (pattern: E followed by exactly 3 digits, case-insensitive), it returns a refusal dict with a title and reason. Otherwise it returns None.

**Why:** Privacy protection. An employee should only see their own expense claims, never another employee's. This check runs in code before any AI call, so a clever prompt cannot bypass it.

**How tested:** Unit tests check that "Show me E012's claims" asked by E017 is refused, while "Show me E017's claims" or "What is my meal limit?" (no ID) from E017 is not refused. Integration test confirms a refused message makes zero AI calls and zero tool calls.

### FR2: Agent loop (agent.py)
**What:** The function `answer(session, text, asker_id)` builds a LangGraph StateGraph with three parts:
- A model step that calls the AI model with the conversation so far and the available tools
- A tool step that calls each requested tool through the MCP server
- A routing edge that sends the work back to the model after tools, or ends after the model's text answer or after 4 AI calls (whichever comes first)

**Why:** An agent lets the model choose which tool to use for each question. The 4-call limit prevents a confused model from looping forever and spending money.

**How tested:** Unit tests verify the agent calls a tool then answers, returns steps in order, stops after 4 AI calls max, and sums token counts. Integration test runs two messages through the chat route to confirm each gets a fresh MCP connection.

### FR3: Return structure
**What:** `agent.answer()` returns a dict with:
- `reply`: the model's final answer text (empty string if stopped at the limit without one)
- `steps`: list of dicts from `ai_step()` and `tool_step()`, in the order they happened
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: counts summed over all AI calls
- `tool_results`: list of `{"name": tool_name, "data": tool_return_value}` for citation tracking

**Why:** The chat page shows these steps to the user, and `handler.py` adds handbook citations from `tool_results`.

**How tested:** Unit tests check that reply, steps, tokens and tool_results all appear in the return dict with correct values.

## Guardrails (enforced in code)

### G1: Privacy enforcement
**Rule:** A message naming another employee's staff ID must be refused before any AI call or tool call.

**How enforced:** `handler.py` calls `guard.refusal_for()` first. If it returns a refusal, `handler.handle()` returns immediately with a refusal step. The agent never runs.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the fake model's call count stays at zero for a refused message.

### G2: Agent call limit
**Rule:** The agent must stop after at most 4 AI calls for one message, even if the model keeps asking for tools.

**How enforced:** The state tracks `ai_calls`. The routing edge checks `if ai_calls >= MAX_AI_CALLS` and ends the graph. The model step increments `ai_calls` and the edge reads it (without changing it).

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times, and confirms it was called at most 4 times.

### G3: State changes only in nodes
**Rule:** LangGraph ignores state changes in edges. Only the model step and tool step may change state.

**How enforced:** The routing edge is a pure function that returns a string ("tool_step", "END"). It reads state but doesn't change it.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the reply is present (a common symptom of edge-modified state is an empty reply).

## What will NOT be done
As stated in the rules, this module does not implement:
- Conversation memory across messages
- Questions back to the user for clarification
- A YAML allow-list of approved questions
- Changes to any file other than `guard.py` and `agent.py` (plus optional extra test file)

These features are in the full production build, not in this learning module.

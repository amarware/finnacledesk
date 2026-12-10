# Code Generation Plan - Module 3b

## Implementation Steps

### Step 1: Implement guard.refusal_for()
- [x] Import `re` module for regex matching
- [x] Define regex pattern: `r'\bE\d{3}\b'` (word boundary, E, exactly 3 digits, word boundary) with case-insensitive flag
- [x] Find all matches in the text
- [x] Convert asker_id to uppercase for comparison
- [x] Check if any found ID (uppercased) is different from asker_id
- [x] If yes, return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] Otherwise return `None`

**Why this approach:** Regex with word boundaries prevents false positives like "EXAMPLE012". The pattern matches the test cases (E012, e012). We uppercase both sides for case-insensitive comparison.

### Step 2: Import dependencies in agent.py
- [x] Import `TypedDict`, `Annotated` from `typing`
- [x] Import `operator` for the reducer
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

**Why this approach:** These are the LangGraph and Gemini types we need, plus the given helper functions.

### Step 3: Define the State type
- [x] Create `class State(TypedDict)` with fields:
  - `conversation`: `Annotated[list[types.Content], operator.add]` (messages accumulate)
  - `steps`: `Annotated[list[dict], operator.add]` (steps accumulate)
  - `ai_calls`: `int` (counter)
  - `input_tokens`: `int` (counter)
  - `output_tokens`: `int` (counter)
  - `total_tokens`: `int` (counter)
  - `tool_results`: `Annotated[list[dict], operator.add]` (results accumulate)
  - `reply`: `str` (last reply text)

**Why this approach:** Annotated fields with `operator.add` tell LangGraph to append lists instead of replacing them. Plain ints and str are replaced. This matches how state updates work in LangGraph.

### Step 4: Implement model_step()
- [x] Define `async def model_step(state: State, session: ClientSession, asker_id: str) -> dict`
- [x] Get tools with `await list_tools(session)`
- [x] Call model with `await call_model(state["conversation"], tools)`
- [x] Extract: content, text, tool_calls, usage_metadata
- [x] Return dict updating state with conversation, ai_calls, tokens, steps, reply (no tool_calls in state)

**Why this approach:** The step returns a dict of state updates. LangGraph merges these into state. We increment ai_calls so the routing edge can check it. The routing edge checks for tool_calls by inspecting the last conversation Content.

### Step 5: Implement tool_step()
- [x] Define `async def tool_step_node(state: State, session: ClientSession, asker_id: str) -> dict`
- [x] Get the last Content from `state["conversation"]` (the model's reply with tool calls)
- [x] Extract tool_calls from that Content's parts
- [x] For each tool call:
  - [x] Record start time
  - [x] Try calling `await call_tool(session, call.name, dict(call.args), asker_id)`
  - [x] Catch exceptions and store them as the result
  - [x] Record end time
  - [x] Append `tool_step(call.name, result, seconds)` to steps list
  - [x] Append `{"name": call.name, "data": result}` to tool_results list (unless it's an exception)
- [x] Create tool reply Content with `tool_reply(calls_and_results)`
- [x] Return dict updating state: append tool reply to conversation, append steps, append tool_results

**Why this approach:** We call each tool the model requested, recording both successes and failures. The tool_reply() function formats them for Gemini.

### Step 6: Implement routing_edge()
- [x] Define `def routing_edge(state: State) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return `END`
- [x] Get the last Content from conversation
- [x] Check if any part has a function_call: return `"tool_step"`
- [x] Otherwise return `END`

**Why this approach:** This edge reads state but doesn't change it. It enforces the 4-call limit and routes to tools only if the model requested them.

### Step 7: Build and invoke the graph
- [x] Create a closure for model_step: `async def model_node(state): return await model_step(state, session, asker_id)`
- [x] Create a closure for tool_step: `async def tool_node(state): return await tool_step_node(state, session, asker_id)`
- [x] Add nodes: `graph.add_node("model_step", model_node)` and `graph.add_node("tool_step", tool_node)`
- [x] Add edges: `graph.add_edge(START, "model_step")`
- [x] Add conditional edge: `graph.add_conditional_edges("model_step", routing_edge)`
- [x] Add edge back: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Create initial state with the user's message
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`

**Why this approach:** Closures capture session and asker_id so the nodes have access to them. The graph structure creates the loop: model → (route) → tool → model → ...

### Step 8: Format the return value
- [x] From `final_state`, extract and return:
  - `reply`: `final_state["reply"]`
  - `steps`: `final_state["steps"]`
  - `ai_calls`: `final_state["ai_calls"]`
  - `input_tokens`: `final_state["input_tokens"]`
  - `output_tokens`: `final_state["output_tokens"]`
  - `total_tokens`: `final_state["total_tokens"]`
  - `tool_results`: `final_state["tool_results"]`

**Why this approach:** The return dict matches what handler.py expects.

### Step 9: Run tests
- [ ] Run `uv run pytest tests/test_module3b.py -v` and verify all tests pass
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [ ] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [ ] Run `uv run check.py` and verify all checks pass

### Step 10: Create test report
- [ ] Quote the actual output from each test command
- [ ] Confirm all success criteria are met

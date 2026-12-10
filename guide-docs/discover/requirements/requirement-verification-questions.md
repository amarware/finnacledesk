# Requirement Verification Questions - Module 3b

## Questions

### Q1: Staff ID pattern matching
When detecting another employee's staff ID in the guard, should we:
- **A. Match only the pattern Exxx or exxx where xxx is exactly 3 digits** ✓ Recommended
- B. Match Exxx with any number of digits (E12, E0123, etc.)
- C. Also check against the actual employee list in data/employees.csv
- D. Other (please describe)

**Reason:** The tests show E012 and e012 as examples. Option A is simplest and matches the test cases, while also preventing false positives from partial matches like "EXAMPLE012".

[Answer]:D, "match the letter E or e followed by exactly three or four digits as a whole word. If any staff ID in the message is different from the asker's own ID, refuse the request before making any AI call."

### Q2: Refusal message tone
For the refusal when someone asks about another employee's claims, the tone should be:
- **A. Brief and clear: "Access denied. You can only view your own expense claims."** ✓ Recommended
- B. Apologetic: "Sorry, but I cannot show you another employee's claims for privacy reasons."
- C. Firm and policy-focused: "Company policy prevents access to other employees' expense information."
- D. Other (please describe)

**Reason:** Option A is clear and direct without over-explaining. This is an internal tool, so employees understand basic access control.

[Answer]: A, "because keeping the conversation, counters, steps, tool results and reply in the state helps us track the complete process without losing any information. Each new message starts fresh without previous conversation memory."

### Q3: Agent state structure
The LangGraph state should track:
- **A. Conversation (list of Content), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str)** ✓ Recommended
- B. Only conversation and reply, deriving everything else at the end
- C. Add more fields like timestamp, asker_id in state
- D. Other (please describe)

**Reason:** Option A tracks everything needed for the return dict and allows the routing edge to check ai_calls without changing state.

[Answer]:A, "Because keeping the conversation, counters, steps, tool results and reply in the state helps us track the complete process without losing any information. Each new message starts fresh without previous conversation memory."

### Q4: When to end the agent loop
The agent should stop when:
- **A. The model returns text without tool calls, OR 4 AI calls have been made** ✓ Recommended
- B. Only when the model returns text (no limit on AI calls)
- C. After exactly 4 AI calls, even if the model returns text earlier
- D. Other (please describe)

**Reason:** Option A matches the requirements: get an answer as soon as the model provides one, but enforce a hard limit to prevent runaway loops.

[Answer]:A, "Because the agent should stop when it gets a final answer or reaches 4 AI calls, even if the reply is empty. The handler.py handles the empty reply by asking the user to contact the Finance team."

### Q5: Tool error handling
If a tool call fails (raises an exception):
- **A. Pass the error back to the model in the tool result, let it try again or answer anyway** ✓ Recommended
- B. Stop the agent immediately and return an error
- C. Skip that tool and continue without telling the model
- D. Other (please describe)

**Reason:** Option A is most robust. The model can explain the problem or try a different approach, and we still respect the 4-call limit.

[Answer]:A, "Because informing the model about tool failures helps it handle errors properly. Use the given tool_reply() and tool_step() functions."

### Q6: Graph routing structure
The routing edge after the model step should:
- **A. Check if tool_calls exist AND ai_calls < MAX_AI_CALLS, route to tool step or END** ✓ Recommended
- B. Always route to tool step (let it decide what to do)
- C. Have separate checks for tool_calls and ai_calls limit
- D. Other (please describe)

**Reason:** Option A is clean: one edge function that makes both checks. If either condition fails (no tools requested, or limit reached), we end.

[Answer]:A, "Because the routing edge should only read the AI call count and go to the tool step if tools are requested and fewer than 4 AI calls have been made. After the tool step, always return to the model. Only the model step updates the counter."

## Assumptions

Based on the given code and tests, I'm assuming:

1. **The MCP session is already initialized**: `agent.answer()` receives a live `ClientSession` from `run_with_mcp()`, so we don't need to open or close it.

2. **Tool results are JSON**: The given `call_tool()` in `mcp_runtime.py` returns Python data (dict or list) parsed from JSON, not raw strings.

3. **Gemini Content objects must be preserved**: The model's reply (`result["content"]`) must be appended to the conversation unchanged, as noted in `model_tools.py`, because Gemini 3 needs its own thought signatures.

4. **Steps list is append-only**: Each step is added to the list in the order it happens, using the given `ai_step()` and `tool_step()` functions.

5. **No conversation memory**: As stated in the rules, this module does not implement conversation history from earlier messages; each message starts fresh.

6. **The model always requests valid tools**: The fake model in tests only requests `get_my_expense_claims`, and the real model is prompted to use available tools, so we don't need to validate tool names before calling them (the MCP runtime will raise an error if needed).

7. **LangSmith tracing is already set up**: The given `call_model()` is already decorated with `@traceable`, so we don't need to add tracing to our graph.

8. **The agent returns immediately if MAX_AI_CALLS is reached**: Even if the model wants to call tools at that point, we stop and return whatever reply text we have (which may be empty).

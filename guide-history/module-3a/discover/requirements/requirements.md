# Requirements - Module 3a: Expense Claims Tool

## Goal
Add `get_my_expense_claims` tool to the MCP server so employees can see their own expense claims. The tool enforces strict security: an employee can never see another employee's claims, regardless of how the question is phrased or what the AI model writes in the arguments.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool reads the employee ID from `ctx.request_context.meta.asker_id` (set by the system in `mcp_runtime.py`), filters `data/expense_claims.csv` to that employee, and returns matching claims as a JSON list.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033.

### FR2: Claims are sorted newest first
Claims are sorted by `submitted_on` date in descending order (most recent submission first).

**Test:** `test_claims_come_newest_first` verifies E012's claims come in order EXP-0031 (2026-12-02) then EXP-0027 (2026-11-21).

### FR3: Each claim has all CSV fields
Each claim in the response includes: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Dates remain in YYYY-MM-DD format. Amount is an integer in rupees.

**Test:** `test_each_claim_has_the_described_fields` checks all eight fields are present and expense_date is YYYY-MM-DD.

### FR4: Tool accepts no inputs
The tool has zero parameters so the AI model has no way to specify an employee ID in the arguments. A Pydantic input model with no fields enforces this.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's inputSchema and verifies properties is empty.

### FR5: Unknown employees get empty list
When the asker_id doesn't match any employee in the claims CSV, the tool returns an empty JSON list `[]`, not an error.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

## Guardrails

### G1: Asker ID comes from system only, never from model
The tool reads asker_id with `getattr(ctx.request_context.meta, "asker_id", None)`. The _meta is set by `mcp_runtime.py` before calling the MCP server. The tool's input schema has no fields, so the AI model cannot pass an employee ID in arguments.

**Enforcement:** The Pydantic input model has no fields. The tool function signature has no parameters beyond ctx: Context.

**Test:** `test_the_tool_takes_no_inputs` verifies the input schema is empty.

### G2: Calls without asker fail immediately
If `ctx.request_context.meta.asker_id` is None (call bypassed mcp_runtime.py or meta wasn't set), the tool raises an error that includes the word "asker" before reading any data.

**Enforcement:** At the start of the tool function, check `if asker_id is None: raise ValueError("No asker information provided")`.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool with empty meta and verifies `result.isError` is True and "asker" appears in the error message.

### G3: No logging to stdout
The MCP server communicates with the desk over stdout using JSON-RPC. Any print() statement breaks the connection. All logging goes to stderr using Python's logging module.

**Enforcement:** Use `logger.info(...)` for log messages. Never use print().

**Test:** Manual verification during test run. If stdout is polluted, the MCP connection fails and all tests error.

## Tool Description (for the AI model)

```
Get the expense claims for the employee who is asking.

Takes no input.

Returns: a JSON list of the employee's expense claims, newest first (by submitted_on date).
Each claim has:
- claim_id: the claim's ID, for example EXP-0033
- employee_id: the employee who made the claim
- expense_date: the date of the expense, in YYYY-MM-DD format
- vendor: the vendor or merchant name
- category: expense category such as "meal", "local_conveyance", "client_entertainment"
- amount: the amount in rupees (integer)
- status: "pending", "approved", or other status
- decided_by: who approved the claim, or empty if pending
- submitted_on: when the claim was submitted, in YYYY-MM-DD format

If the employee has no claims, returns an empty list.
```

## Out of Scope
- Reading employee data from employees.csv (not needed for this tool)
- Filtering by status, date range, or category (the agent will do this if needed)
- Aggregating amounts or calculating totals
- Writing or modifying claims
- Part 3b: the agent that decides when to call this tool

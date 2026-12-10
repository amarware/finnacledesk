# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**Changes:**
- Import the `csv` module at the top (for reading expense_claims.csv)
- Import `Path` from `pathlib` (for file path handling)
- Create `GetMyExpenseClaimsInput` Pydantic model with no fields (empty input validation)
- Create `get_my_expense_claims()` function decorated with `@mcp.tool()`
- Inside the function:
  - Read asker_id from context meta with `getattr(ctx.request_context.meta, "asker_id", None)`
  - If asker_id is None, raise ValueError with message containing "asker"
  - Log the call with `logger.info()`
  - Open and read `data/expense_claims.csv` with csv.DictReader
  - Filter rows where employee_id matches asker_id
  - Sort by submitted_on descending (newest first)
  - Return JSON string of the list

**Why this file:** This is the MCP server where all tools live. The module requires adding one tool here.

## Tests to Write

No new test files needed. The module provides `tests/test_module3a.py` which is locked and already complete.

**Tests to run:**
1. `uv run pytest tests/test_module3a.py` - all 7 tests in the locked test file
2. `uv run tools_check.py --as E017` - manual verification for E017
3. `uv run tools_check.py --as E012` - manual verification for E012  
4. `uv run check.py` - full system check

## What We Will NOT Do

- Change `mcp_runtime.py` - it already passes asker_id in _meta correctly
- Change `tests/test_module3a.py` - it's locked
- Change `data/expense_claims.csv` or `data/employees.csv` - they are given data files
- Add error handling for missing CSV file (assume it exists)
- Add validation for CSV structure (assume it's well-formed)
- Build the agent that calls this tool (that's part 3b)
- Add any FastAPI routes or modify handler.py (the tool is MCP-only until 3b)
- Modify any other existing tools

## Work Estimate

This is one small unit of work: add approximately 40 lines to one file, following the pattern of the existing `search_handbook` tool.

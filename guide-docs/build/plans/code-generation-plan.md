# Code Generation Plan - Module 3a

## Steps

### Step 1: Add imports to server.py
- [x] Import `csv` module at the top of the file
- [x] Import `Path` from `pathlib` module

**Why:** We need csv.DictReader to parse the CSV file, and Path to construct the file path relative to the project root.

---

### Step 2: Create the input validation model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] It should be a Pydantic BaseModel with no fields (empty class body or just `pass`)

**Why:** Following the pattern of SearchHandbookInput, we validate inputs with Pydantic. An empty model enforces that the tool accepts no arguments, so the AI model cannot specify an employee ID.

---

### Step 3: Define the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring for the AI model describing what it returns, all fields with formats, and that it takes no input

**Why:** The @mcp.tool() decorator registers it with FastMCP. The docstring becomes the tool's description that the AI model sees, so it must be detailed. The function takes only ctx: Context, no other parameters, enforcing zero inputs.

---

### Step 4: Read and validate the asker
- [x] Inside the function, call `asker_id = asker_id_from(ctx)` to get the asker
- [x] Check `if asker_id is None:` and raise `ValueError("No asker information provided")`
- [x] Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Guardrail G2 requires failing immediately if there's no asker. Using the existing helper function asker_id_from() keeps the code consistent. Logging helps with debugging and audit trails.

---

### Step 5: Read and filter the CSV
- [x] Construct the file path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file and create a csv.DictReader
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Collect matching rows into a list

**Why:** The CSV is in the data/ directory at the project root. DictReader gives us each row as a dictionary with column names as keys. We filter to only the asker's claims to satisfy FR1.

---

### Step 6: Sort the claims
- [x] Sort the filtered list by `submitted_on` field in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

**Why:** FR2 requires newest first. The submitted_on field is in YYYY-MM-DD format, which sorts correctly as strings in descending order.

---

### Step 7: Return the result as JSON
- [x] Return `json.dumps(sorted_claims, ensure_ascii=False)`

**Why:** The tool must return a JSON string. ensure_ascii=False allows Unicode characters in vendor names. This matches the pattern used in search_handbook.

---

## Verification Before Stopping

After writing the code:
- [ ] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [ ] Run `uv run tools_check.py --as E017` and verify it lists EXP-0033 only
- [ ] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031, EXP-0027 only
- [ ] Run `uv run check.py` and verify every line passes

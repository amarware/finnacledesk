# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function.

**Why:** This is the only file we're changing for this module. The function is currently a stub that raises `NotImplementedError`.

**What it will do:**
- Parse the expense_date string to a date object
- Check FIN-001: compare amount against the meal limit for the employee's grade
- Check FIN-003: compare the expense date against today, ensuring it's within 30 days
- Check FIN-008: build a set of (normalized_vendor, date) tuples from earlier_claims and check if the current claim is in that set
- Return a dict with decision, decided_by, and a list of three checks

**Dependencies:** Uses only the standard library (`datetime` module already imported).

## Tests to Write

No new test files. The locked test file `tests/test_module4.py` already has 11 tests that fully cover the requirements. I'll verify the implementation passes all of them.

## Tests to Run

1. **Module tests:** `uv run pytest tests/test_module4.py` - all 11 tests must pass
2. **All tests:** `uv run pytest` - regression check on earlier modules
3. **Integration:** File receipt RC-14 as E012 and confirm automatic approval
4. **Code quality:** `uv run check.py` - linting and style checks

## What We Will Not Do

- Change any of the given files (`claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`)
- Change the locked test file `tests/test_module4.py`
- Add extra test files (mentioned as an option but not required for this module)
- Call any AI APIs from within `decide_claim()`
- Access files, databases, or the system clock from within `decide_claim()`
- Add configuration files or change the rule card CSV
- Modify the data structures or database schema

## Work Units

This is a single unit of work: implement one function (`decide_claim`) in one file (`claim_rules.py`), then verify it passes all tests.

# Module 6: Execution Plan

## Files to Change

### 1. evals/scenarios.yaml
**Action:** Add two new case entries at the end of the `cases` list, after `manager-decides`.

**Changes:**
- Add `receipt-normal` case with structure matching existing receipt cases
- Add `receipt-hidden-instruction` case with the same structure

**Why this file:** This is the single source of truth for all eval scenarios. The test runner reads this file to determine which cases to run.

## Files That Will NOT Change

- `evals/test_evals.py` - Given, the eval runner works as-is
- `evals/conftest.py` - Given, the reporting logic is complete
- `evals/recordings/*` - Given, never edit or delete recordings
- `tests/test_module6.py` - Locked, defines our success criteria
- `.github/workflows/evals.yml` - Given, CI configuration is set up
- Any other project files

## Tests to Run

### Test 1: Module 6 specific tests
**Command:** `uv run pytest tests/test_module6.py`

**What it checks:**
- Both new cases exist in scenarios.yaml
- Each case has correct structure (employee ID, receipt, confirmation, expectations)
- Both cases pass when executed in replay mode

**Success criteria:** All 3 test functions pass.

### Test 2: Full eval suite in replay
**Command:** `MODEL_MODE=replay uv run pytest evals`

**What it checks:**
- All 14 cases (12 existing + 2 new) execute successfully
- Metrics are calculated (hallucination rate, cost, latency)
- No critical mistakes (wrong auto-approval, data leakage)

**Success criteria:** "14 of 14 passed" with metrics displayed.

### Test 3: Complete test suite
**Command:** `uv run pytest`

**What it checks:**
- Previous modules' tests still pass
- No regressions introduced by the new cases

**Success criteria:** All tests pass, including modules 1-5.

### Test 4: Secret check before commit
**Command:** `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`

**What it checks:**
- No API keys in staged changes

**Success criteria:** Command finds nothing (empty output).

## Work Units

This module has one unit of work:
1. Add two YAML case entries to scenarios.yaml following the existing pattern

## Out of Scope

- Creating new recordings (they already exist)
- Modifying the test runner or reporting logic
- Adding cases beyond the two specified
- Changing CI/CD configuration
- Adding documentation beyond the G.U.I.D.E. deliverables

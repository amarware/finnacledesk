# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Parse the expense date
- [x] Convert claim["expense_date"] from string (YYYY-MM-DD) to datetime.date object
- [x] Handle the case where the date string might be invalid (though tests assume valid dates)

### Step 2: Build the duplicate detection set
- [x] Create a helper function to normalize vendor strings: lowercase, strip, and collapse multiple spaces to one
- [x] Build a set of (normalized_vendor, expense_date_string) tuples from earlier_claims
- [x] This set is built once before any checks, making each duplicate lookup O(1)

### Step 3: Implement FIN-001 meal limit check
- [x] Get the meal limit from rules["meal_limit"].get(claim["grade"])
- [x] If the grade is not in the dict (returns None), mark the check as failed
- [x] If the limit exists, compare claim["amount"] <= limit
- [x] Create the check dict with rule_id="FIN-001", name describing the rule, checked showing what was compared (amount, limit, grade), and passed boolean

### Step 4: Implement FIN-003 deadline check
- [x] Calculate age in days: (today - expense_date).days
- [x] Check if age <= rules["max_age_days"] (30)
- [x] Create the check dict with rule_id="FIN-003", name, checked showing the dates and age, and passed boolean

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor
- [x] Check if (normalized_vendor, claim["expense_date"]) is in the duplicate set
- [x] Create the check dict with rule_id="FIN-008", name, checked showing what was compared, and passed boolean

### Step 6: Determine the decision
- [x] If FIN-008 failed (duplicate found), return decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (past deadline), return decision="refused", decided_by="FIN-003"
- [x] Else if FIN-001 failed (over limit or no limit), return decision="manager_review", decided_by=""
- [x] Else all checks passed, return decision="approved", decided_by="AUTO-001"

### Step 7: Build and return the result dict
- [x] Return {"decision": ..., "decided_by": ..., "checks": [check1, check2, check3]}
- [x] Ensure checks are in order: FIN-001, FIN-003, FIN-008

### Step 8: Verify implementation
- [ ] Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass
- [ ] Run `uv run pytest` to check for regressions
- [ ] Run `uv run check.py` to verify code quality

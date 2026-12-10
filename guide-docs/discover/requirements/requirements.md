# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or sent to a manager, using three finance rules applied in pure Python code. The function must be testable without any AI calls, file access, database queries, or system clock dependencies.

## Functional Requirements

### FR1: Meal limit check (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade from the rules dict. 
- If the amount is at or below the limit, the check passes.
- If the amount exceeds the limit, the check fails and the claim goes to manager review.
- If the grade is not in the rules (empty string or unknown grade), the check fails and the claim goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Deadline check (FIN-003)
The function checks whether the expense date is within the maximum age in days from today's date.
- An expense that is at most 30 days old passes (30 days passes, 31 days fails).
- Dates are compared as `datetime.date` objects, not strings.
- If the check fails, the claim is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Duplicate check (FIN-008)
The function checks whether the same vendor and expense date appear in the employee's earlier claims.
- Vendors are compared ignoring capitals and extra spaces: "Cafe  Aroma " matches "CAFE AROMA".
- Build a set of (normalized_vendor, date) tuples from earlier_claims once, so each check is a single lookup.
- If a duplicate is found, the claim is refused with decided_by "FIN-008".
- Duplicates take priority over deadline failures when both fail.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`

### FR4: Decision logic
The function returns a dict with decision, decided_by, and checks.
- If a duplicate (FIN-008), return `{"decision": "refused", "decided_by": "FIN-008"}`.
- Else if past deadline (FIN-003), return `{"decision": "refused", "decided_by": "FIN-003"}`.
- Else if all three checks pass, return `{"decision": "approved", "decided_by": "AUTO-001"}`.
- Otherwise (over limit or unknown grade), return `{"decision": "manager_review", "decided_by": ""}`.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`

### FR5: Check trail
Each check in the result describes what was compared and whether it passed.
- All three checks are always recorded, in order: FIN-001, FIN-003, FIN-008.
- Each check is a dict with `rule_id`, `name`, `checked` (a human-readable string), and `passed` (boolean).

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: Pure function**
`decide_claim()` makes no AI calls, reads no files, queries no database, and accesses no system clock. Everything it needs arrives as arguments. This prevents the function from being influenced by external state or manipulated by malicious input (like receipt text that tries to give orders). Code that decides on facts can't be talked into anything.

**Enforcement:** The function signature accepts only the four arguments (claim, rules, earlier_claims, today). Tests pass in all data, so no external dependencies are needed or possible.

**G2: Conservative approval**
Anything not clearly fine goes to manager review, never to automatic approval. Only claims that pass all three rules are approved.

**Enforcement:** Decision logic checks all three rule results. If the meal limit check fails (over limit or no known grade), the decision is "manager_review", not "approved". Only when all three checks pass does the function return "approved" with "AUTO-001".

**G3: Duplicate priority**
When multiple rules fail, duplicates are detected first to prevent duplicate payments even if other issues exist.

**Enforcement:** The decision logic checks FIN-008 (duplicate) before FIN-003 (deadline) when setting decided_by for refusals.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` passes all 11 tests covering each rule, edge cases (at limit, 30 vs 31 days), grade variations, and decision priority.

2. **Integration test:** Filing RC-14 as E012 results in automatic approval (AUTO-001), showing the function integrates correctly with the receipt flow and claim_decision.py's guardrails.

3. **Code quality:** `uv run check.py` confirms the implementation follows project style and has no linting errors.

4. **Regression:** `uv run pytest` passes all earlier module tests, confirming no existing functionality broke.

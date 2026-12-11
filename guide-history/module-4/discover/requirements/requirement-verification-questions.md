# Module 4: Requirements Questions

## Questions

### Q1: Check order when multiple rules fail
If a claim fails both the duplicate check (FIN-008) and the deadline check (FIN-003), which decided_by should be returned?

**Options:**
- A) FIN-008 (duplicate check always wins)
- B) FIN-003 (deadline check wins)
- C) The first one encountered in the check order
- D) Other (please describe)

**Recommended:** A) FIN-008 (duplicate check always wins)

**Why:** The test `test_a_duplicate_wins_over_the_deadline` explicitly confirms that duplicates take priority over deadline failures.

[Answer]:


### Q2: Vendor normalization details
When comparing vendors for duplicates, what exactly does "ignoring capitals and extra spaces" mean?

**Options:**
- A) Convert to lowercase, strip leading/trailing spaces, reduce internal runs of spaces to one space each
- B) Remove all spaces completely and convert to lowercase
- C) Case-insensitive comparison only, preserve all spaces
- D) Other (please describe)

**Recommended:** A) Convert to lowercase, strip leading/trailing spaces, reduce internal runs of spaces to one space each

**Why:** The test example shows "Cafe  Aroma " (with trailing space and double space) matching "CAFE AROMA", which means we normalize both by lowercasing and collapsing spaces. This matches what claims_store.normalise_vendor() does.

[Answer]:


### Q3: Date comparison boundary
For the 30-day deadline, does "30 days old passes, 31 fails" mean counting from the beginning of `today`?

**Options:**
- A) Yes, compare expense_date against today, where (today - expense_date).days <= 30 passes
- B) Compare calendar date arithmetic only, not time-of-day
- C) Count business days excluding weekends
- D) Other (please describe)

**Recommended:** A) Yes, compare expense_date against today, where (today - expense_date).days <= 30 passes

**Why:** The tests show expense_date "2026-11-09" passes when today is date(2026, 12, 9), which is exactly 30 days. And "2026-11-08" fails, which is 31 days. Simple calendar day subtraction.

[Answer]:


### Q4: Grade not in meal_limit rules
If an employee's grade is not in the rules["meal_limit"] dict (e.g., grade "4" or grade ""), what should happen?

**Options:**
- A) Goes to manager_review with decided_by ""
- B) Treat as if limit is 0 and refuse
- C) Raise an exception
- D) Other (please describe)

**Recommended:** A) Goes to manager_review with decided_by ""

**Why:** The test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms empty grade "" should go to manager_review, and the docstring says "anything not clearly fine goes to manager_review, never to approval".

[Answer]:


### Q5: Check structure in the result
Each check dict must have rule_id, name, checked, and passed. What should "checked" contain?

**Options:**
- A) A human-readable description of what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")
- B) Just the values (e.g., "2600, 2500")
- C) A boolean or status code
- D) Other (please describe)

**Recommended:** A) A human-readable description of what was compared

**Why:** The test `test_each_check_says_what_was_compared` asserts that check["checked"] is truthy (non-empty string) and check["passed"] is a boolean. The docstring says each check records "what was compared", suggesting a descriptive string.

[Answer]:


### Q6: All three checks always recorded?
Should the result always include all three checks (FIN-001, FIN-003, FIN-008), even if an early check causes refusal?

**Options:**
- A) Yes, run and record all three checks every time
- B) Stop after the first failed check that causes refusal
- C) Only record checks that were actually evaluated
- D) Other (please describe)

**Recommended:** A) Yes, run and record all three checks every time

**Why:** The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts the result has exactly three checks with rule_ids ["FIN-001", "FIN-003", "FIN-008"], and the test `test_a_duplicate_wins_over_the_deadline` implies both checks were evaluated. Recording all checks provides a complete audit trail.

[Answer]:


## Assumptions

1. **Date objects:** The claim's expense_date arrives as a string (YYYY-MM-DD format), and must be converted to datetime.date for comparison with `today`.

2. **Amount is numeric:** The claim's amount arrives as a numeric type (int or float), not a string.

3. **Earlier claims structure:** Each dict in earlier_claims has at least "vendor" (string) and "expense_date" (string in YYYY-MM-DD format).

4. **Vendor can be empty:** While unusual, vendor could be an empty string or None, and should be handled without crashing.

5. **Check order matches rule order:** The checks list should appear in the same order as the rules are evaluated: FIN-001, then FIN-003, then FIN-008.

# Requirements Verification Questions - Module 3a

## Question 1: Date field format in expense_claims.csv
I see the CSV has dates in YYYY-MM-DD format. Should the tool return them exactly as they appear in the CSV, or convert them to Python date objects first?

A. Return dates as strings, exactly as in CSV (YYYY-MM-DD format)
B. Convert to Python date objects, then serialize to JSON
C. Return as ISO-8601 datetime strings with time component
D. Other (please describe)

**Recommended:** A
**Reason:** The CSV has dates in YYYY-MM-DD format already, and the tests expect this format. No need to convert.

[Answer]: A

---

## Question 2: Error message when asker_id is None
When a call has no asker_id in _meta, what specific error message should the tool raise?

A. "Missing asker_id in request metadata"
B. "No asker information provided"
C. "Asker ID is required"
D. Other (please describe)

**Recommended:** B
**Reason:** The test checks that "asker" appears in the error message (lowercase), so this is clear and passes the test.

[Answer]: B

---

## Question 3: Empty input validation approach
The tool must accept no inputs. Should I use an empty Pydantic model or no model at all?

A. Use an empty Pydantic model class with no fields (follows search_handbook pattern)
B. Skip the input model entirely since there are no inputs to validate
C. Use a model with `class Config: extra = "forbid"` to explicitly reject any input
D. Other (please describe)

**Recommended:** A
**Reason:** Follows the pattern in search_handbook where SearchHandbookInput validates the inputs. For consistency, create a GetMyExpenseClaimsInput with no fields.

[Answer]: A

---

## Question 4: CSV reading approach
How should the tool read the expense_claims.csv file?

A. Read the entire CSV into memory, filter by employee_id, sort by submitted_on descending
B. Use pandas for CSV reading and filtering
C. Stream the CSV row by row for memory efficiency
D. Other (please describe)

**Recommended:** A
**Reason:** The dataset is small (synthetic test data), so simplicity is better than optimization. Use Python's csv.DictReader, filter the rows, and sort by submitted_on.

[Answer]: A

---

## Question 5: Sorting field for "newest first"
The requirement says "newest first". Which date field should determine the sort order?

A. submitted_on (when the employee submitted the claim)
B. expense_date (when the expense occurred)
C. Both fields should be considered
D. Other (please describe)

**Recommended:** A
**Reason:** Test test_claims_come_newest_first expects E012's claims in order EXP-0031, EXP-0027. Looking at the CSV, EXP-0031 has submitted_on=2026-12-02, EXP-0027 has submitted_on=2026-11-21. This confirms newest is by submitted_on descending.

[Answer]: A

---

## Question 6: Logging level
When the tool is called, should it log the asker_id like search_handbook does?

A. Yes, log at INFO level: "get_my_expense_claims called by {asker_id}"
B. Yes, log at DEBUG level for less noise
C. No, don't log tool calls for this sensitive data
D. Other (please describe)

**Recommended:** A
**Reason:** Follows the existing pattern in search_handbook, which logs at INFO level. Helps with debugging and audit trails.

[Answer]: A

---

## Assumptions

1. **CSV file location:** The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root (same as where the MCP server runs).

2. **Field names match exactly:** The CSV column names (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) will be returned as-is in the JSON response.

3. **Empty result handling:** When an employee has no claims (or unknown employee_id), the tool returns an empty list `[]`, not an error.

4. **Amount field:** The amount field in the CSV is an integer representing rupees. The tool description will state this clearly, but no conversion is needed.

5. **Status field values:** Status can be "approved", "pending", or other values. The tool returns whatever is in the CSV without validation.

6. **decided_by field:** This field can be empty (for pending claims). The tool includes it in the response as-is.

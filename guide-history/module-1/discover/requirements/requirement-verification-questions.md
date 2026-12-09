# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on rate limits vs other errors
When Gemini returns an error, should the function retry **all** errors, or only specific ones like rate limits (503) and temporary failures?

**Options:**
- A) Retry all errors (recommended) - Simpler logic, matches the test expectations
- B) Retry only 429/503 status codes - More precise, avoids retrying permanent errors
- C) Retry based on error message content - Most flexible but complex
- D) Other (please describe)

**Recommendation:** A - The tests show any RuntimeError being retried, and the prompt says "when Gemini is busy" but doesn't specify how to detect that. Retrying all errors is simpler and safer for a service desk.

[Answer]:A, because the function should retry any API failure and stop after a maximum of three attempts, as required by the tests.

---

## Question 2: What to log during retries
Should the function log retry attempts so we can debug issues in production?

**Options:**
- A) Log each retry attempt with the error (recommended) - Helpful for debugging
- B) Log only when all retries fail - Minimal logging
- C) No logging at all - Keep it silent
- D) Other (please describe)

**Recommendation:** A - The module already has logging configured. Logging retries helps students see what's happening and helps in production debugging.

[Answer]: A, because logging retry attempts helps us identify errors and understand why the API call failed, without exposing API keys or sensitive data.

---

## Question 3: Empty response handling
If Gemini returns a response with no text (empty or None), should the function:

**Options:**
- A) Return empty string "" for reply (recommended) - Matches the docstring
- B) Raise an error - Treat it as a failure
- C) Retry the call - Assume it's a temporary issue
- D) Other (please describe)

**Recommendation:** A - The docstring says `reply: the answer's text ("" if there is none)`, so return "" and let the handler deal with it.

[Answer]: A, because the docstring clearly specifies that an empty response should return an empty string instead of raising an error.

---

## Question 4: Duration measurement scope
Should the duration field include only the successful call, or the total time including all retry attempts?

**Options:**
- A) Total time including all retries (recommended) - Gives true cost/latency
- B) Only the successful call - Shows just the final attempt
- C) Average per attempt - Statistical view
- D) Other (please describe)

**Recommendation:** A - The docstring says "the seconds the call took, including any retries", so measure from start to finish.

[Answer]: A ,the total time, including the retries and waits, as the docstring says.

---

## Assumptions
1. The `google-genai` library is already installed (it's in pyproject.toml)
2. The existing `@traceable` decorator will work with any dict we return that has a `usage_metadata` key
3. The tests define the exact return format expected (reply, usage_metadata with specific keys, duration)
4. The GeminiAPIError message should be short and human-friendly since handler.py shows it to employees
5. Time measurement can use Python's `time.time()` for simplicity

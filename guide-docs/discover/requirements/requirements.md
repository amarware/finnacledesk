# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini()` to reliably ask Google's Gemini AI model one question and return its answer with accurate token counts. The function must handle temporary failures with retries and report real timing, so FinnacleDesk can answer employees reliably and track AI costs accurately.

## Functional Requirements

### FR1: Call Gemini API
The function must use the Google GenAI SDK to send a message to Gemini with a system instruction. Specifically:
- Create a client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- Return the response text, or empty string if the response has no text

**Test:** `test_it_returns_the_answer` checks that the function returns Gemini's reply text. `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed.

### FR2: Extract real token counts
The function must read token counts from the API response's `usage_metadata` and return them in a dict with keys `input_tokens`, `output_tokens`, and `total_tokens`. The counts come from the response's `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields. Never estimate or calculate these values - they must come directly from Gemini's response.

**Test:** `test_it_returns_the_real_token_counts` checks that the returned usage_metadata dict has the exact structure and values from the API response.

### FR3: Retry on failure
If the API call fails with any error, retry up to 3 attempts total, waiting longer between each attempt. Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. Log each retry attempt with the error message. After 3 failed attempts, raise `GeminiAPIError` with a short, human-friendly message.

**Test:** `test_a_failure_is_retried` checks that one failure is followed by a successful retry. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR4: Measure total duration
The function must measure and return the total elapsed time in seconds, from the start of the first attempt to the completion (success or final failure), including all retry waits. Use `time.time()` to capture timestamps.

**Test:** `test_it_reports_how_long_the_call_took` checks that the duration field exists and is a non-negative number.

## Guardrails

### G1: API key security
The API key must only be read from the environment variable `GEMINI_API_KEY` (loaded from `.env`). The key must never be printed to logs, written to files, or included in error messages.

**How enforced:** The code uses `os.getenv("GEMINI_API_KEY")` only, with no logging of the key value. The finish checklist includes a grep command that checks staged files for API key patterns.

### G2: Preserve tracing
The existing `@traceable` decorator line above `call_gemini()` must remain unchanged. This decorator sends call metadata to LangSmith for cost tracking. The decorator reads token counts from the `usage_metadata` key in the returned dict.

**How enforced:** The code generation plan specifies keeping the `@traceable` line. Tests verify the returned dict structure matches what LangSmith expects.

### G3: No changes to locked files
The function must work with the existing test file (`tests/test_module1.py`) and all given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) without modifying them.

**How enforced:** The execution plan limits changes to `gemini_client.py` only. The checklist verifies no locked files are changed.

## Summary
This module implements one function with 4 key behaviors: call Gemini's API, extract real token counts, retry on failures (up to 3 times), and measure total duration. The function must keep API keys secure, preserve the tracing decorator, and work with all existing files unchanged.

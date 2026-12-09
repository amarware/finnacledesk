# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py` (modify)
**What:** Fill in the body of `call_gemini()` function (currently raises NotImplementedError)

**Changes:**
- Add a retry wrapper using tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create an inner function that makes the actual API call
- Measure total duration from start to finish using `time.time()`
- Create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with the correct parameters
- Extract token counts from `response.usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)
- Handle empty responses by returning "" for reply
- Log retry attempts
- Catch all exceptions after 3 retries and raise `GeminiAPIError` with a short message
- Return dict with keys: `reply`, `usage_metadata`, `duration`

**Why:** This is the only file that needs implementation. All other files are given and working.

## Tests to Write

### Unit tests (already exist)
The locked test file `tests/test_module1.py` has 7 tests:
- `test_it_returns_the_answer` - Checks reply text is returned
- `test_it_returns_the_real_token_counts` - Verifies token count structure
- `test_it_sends_the_question_and_the_instruction` - Checks API call parameters
- `test_it_reports_how_long_the_call_took` - Verifies duration is measured
- `test_a_failure_is_retried` - Checks retry on first failure
- `test_it_gives_up_after_three_attempts` - Verifies exactly 3 attempts
- `test_live_gemini_answers` - Live test (skipped unless RUN_LIVE=1)

**No new test files needed** - the existing tests cover all requirements.

### Integration tests
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test through the CLI
- Test through the chat API with `POST /api/chat` to verify end-to-end flow
- Run `uv run check.py` to verify all setup checks pass

## What We Will Not Do

1. **Not changing any given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py` stay exactly as they are
2. **Not modifying the imports or decorators:** Keep the existing imports, `MODEL_NAME`, `GeminiAPIError`, and `@traceable` line unchanged
3. **Not adding conversation history:** Module 1 handles single messages only; history comes in Module 3
4. **Not adding image support:** Module 1 is text-only; images come in Module 2
5. **Not changing library versions:** Keep all versions in `pyproject.toml` as specified
6. **Not adding extra error handling in handler.py:** The existing `GeminiAPIError` handling is sufficient
7. **Not adding new features:** Only implement what's in the requirements - no token caching, no response streaming, no prompt engineering

## Order of Work

1. Write the implementation in `gemini_client.py`
2. Run unit tests: `uv run pytest tests/test_module1.py`
3. Test through CLI: `uv run ask.py` with a sample question
4. Test through API: `POST /api/chat` using TestClient
5. Run all checks: `uv run check.py`
6. Fix any failures and re-verify

## Estimated Effort
One small unit of work: implementing one function (~30-40 lines of code) with well-defined behavior and existing tests.

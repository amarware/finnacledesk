# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Set up timing and retry structure
- [x] Record the start time using `time.time()` at the very beginning of the function
- [x] Define an inner function (e.g., `_make_call()`) that will contain the actual API call logic
- [x] Apply the `@retry` decorator from tenacity to this inner function with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, 2s, 4s between attempts
  - `before_sleep=before_sleep_log(logger, logging.WARNING)` - log each retry attempt
  - `reraise=True` - let the final exception bubble up after all retries fail

### Step 2: Implement the API call
- [x] Inside the inner function, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config object: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object from the inner function

### Step 3: Extract the response data
- [x] Call the inner function and capture its response: `response = _make_call()`
- [x] Get the reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens` from `prompt_token_count`
  - `output_tokens` from `candidates_token_count`
  - `total_tokens` from `total_token_count`

### Step 4: Build the return dict
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Create the usage_metadata dict with the three token count keys
- [x] Return a dict with keys: `reply`, `usage_metadata`, `duration`

### Step 5: Handle failures after retries
- [x] Wrap the call to the inner function in a try-except block
- [x] Catch any exception that escapes after all 3 retry attempts
- [x] Log the final failure at ERROR level
- [x] Raise `GeminiAPIError` with a short, human-friendly message like "Gemini API unavailable after 3 attempts"

### Step 6: Import the retry utilities
- [x] Add import at the top of the file (if not already present): `from tenacity import retry, stop_after_attempt, wait_exponential, before_sleep_log`

## Code Structure Overview

```python
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    @retry(stop=..., wait=..., before_sleep=..., reraise=True)
    def _make_call():
        # Create client
        # Call API
        # Return response
    
    try:
        response = _make_call()
        # Extract reply and tokens
        # Build return dict
    except Exception as e:
        # Log and raise GeminiAPIError
    
    duration = time.time() - start_time
    return {...}
```

## Validation After Each Step

- After Step 1-2: The function should compile without syntax errors
- After Step 3-4: Run `uv run pytest tests/test_module1.py::test_it_returns_the_answer` to verify basic return structure
- After Step 5: Run all unit tests with `uv run pytest tests/test_module1.py`
- After Step 6: Verify imports are correct and no unused imports remain

## Expected Outcome

A working `call_gemini()` function that:
- Takes ~35-45 lines of code including comments
- Passes all 6 unit tests in `tests/test_module1.py`
- Returns the correct dict structure with real token counts
- Retries exactly 3 times on failures with exponential backoff
- Logs retry attempts for debugging
- Raises GeminiAPIError with a friendly message after 3 failures

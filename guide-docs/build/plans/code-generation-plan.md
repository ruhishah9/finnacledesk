# Code Generation Plan - Module 1: Gemini API Call

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define `_call_with_retry(message_text, system_instruction)` helper function
- [x] Add `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] Inside the helper: create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object directly

**Why separate helper:** Tenacity's `@retry` decorator needs to wrap the actual API call. By putting it in a helper, the outer `call_gemini()` can measure total time including all retries.

### Step 2: Implement timing measurement
- [x] At the start of `call_gemini()`, record `start_time = time.time()`
- [x] After getting the response, calculate `duration = time.time() - start_time`

**Why:** The `duration` field must include all retries and waits, so we measure at the outer function level.

### Step 3: Call the helper with error handling
- [x] Wrap the helper call in a try-except block
- [x] On success, capture the response
- [x] Catch all exceptions (tenacity's `RetryError` or any other exception)
- [x] If caught, raise `GeminiAPIError("Gemini unavailable after 3 attempts")`

**Why:** After 3 attempts, tenacity raises `RetryError`. We catch it and convert to our custom `GeminiAPIError` that handler.py knows how to handle.

### Step 4: Extract reply text safely
- [x] Check if response has a `text` attribute using `getattr(response, "text", "")`
- [x] If missing or None, use empty string `""`
- [x] Store in `reply` variable

**Why:** The API might return a response without text in edge cases; we default to empty string rather than failing.

### Step 5: Extract token counts safely
- [x] Get `usage_metadata` from response with `getattr(response, "usage_metadata", None)`
- [x] Extract `input_tokens = getattr(usage_metadata, "prompt_token_count", 0) if usage_metadata else 0`
- [x] Extract `output_tokens = getattr(usage_metadata, "candidates_token_count", 0) if usage_metadata else 0`
- [x] Extract `total_tokens = getattr(usage_metadata, "total_token_count", 0) if usage_metadata else 0`

**Why:** Token counts drive LangSmith's cost tracking. We use `getattr` with defaults to handle missing fields gracefully, but always return the real counts when available.

### Step 6: Build and return the result dict
- [x] Create return dict with keys: `reply`, `usage_metadata`, `duration`
- [x] `usage_metadata` contains sub-dict with `input_tokens`, `output_tokens`, `total_tokens`
- [x] Return the dict

**Why:** This structure matches what handler.py expects and what the `@traceable` decorator needs for LangSmith cost tracking.

### Step 7: Verify with unit tests
- [x] Run `uv run pytest tests/test_module1.py`
- [x] Confirm all 7 tests pass (6 pass, 1 skipped for live)

### Step 8: Verify with integration test
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Confirm reply text appears and usage shows real token counts > 0

### Step 9: Verify with system check
- [x] Run `uv run check.py`
- [x] Confirm all 7 checks show PASS

## Code Structure Preview

```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
def _call_with_retry(message_text: str, system_instruction: str):
    """Helper that makes the actual API call with retry logic."""
    # Create client and call generate_content
    # Return response

def call_gemini(message_text: str, system_instruction: str) -> dict:
    """Main function that times the call and structures the result."""
    start_time = time.time()
    
    try:
        # Call helper
        response = _call_with_retry(message_text, system_instruction)
    except Exception:
        # All retries failed
        raise GeminiAPIError("Gemini unavailable after 3 attempts")
    
    duration = time.time() - start_time
    
    # Extract reply and tokens safely
    # Build result dict
    # Return
```

## Technical Notes

**Tenacity retry behavior:** The decorator will retry on any exception raised by the wrapped function. After 3 attempts, it raises `tenacity.RetryError` which wraps the last exception.

**Exponential backoff:** With `multiplier=1, min=1, max=4`, the waits are roughly: 1 second before attempt 2, 2 seconds before attempt 3. The `max=4` caps any wait.

**LangSmith integration:** The existing `@traceable` decorator on `call_gemini()` will automatically capture the returned dict and extract `usage_metadata` for cost tracking. No changes needed to the decorator.

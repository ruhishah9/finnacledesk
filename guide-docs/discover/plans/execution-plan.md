# Execution Plan - Module 1: Gemini API Call

## Overview
Implement the body of `call_gemini()` in `gemini_client.py` to call Google's Gemini API with retry logic and return structured results with token counts.

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`).

**Why:** This is the only deliverable for Module 1. The function signature, imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator are already in place.

**Changes:**
- Create a helper function decorated with `@retry` from tenacity to handle the actual API call with exponential backoff
- In `call_gemini()`, record start time, call the helper, calculate duration
- Extract reply text from response (default to empty string if missing)
- Extract token counts from `usage_metadata` (default to 0 for any missing values)
- Return dict with `reply`, `usage_metadata`, and `duration` keys
- If all retries fail, catch the final exception and raise `GeminiAPIError`

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module1.py`

**What it tests:** Seven tests with a fake Gemini client:
- Correct API call structure (model, contents, config)
- Reply text is returned
- Real token counts from response metadata
- Duration is measured
- Failures trigger retry
- Exactly 3 attempts before giving up
- Live test with real API (skipped unless `RUN_LIVE=1`)

**Expected:** All tests pass except the live test (skipped).

### 2. Integration test via CLI
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**What it tests:** Full stack from CLI through handler to Gemini client, with real API.

**Expected:** JSON output with `reply` text, `steps`, and `usage` showing real token counts > 0.

### 3. System validation
**Command:** `uv run check.py`

**What it tests:** All seven checks including environment settings, endpoints (GET /, GET /api/employees, POST /api/chat), Gemini API, LangSmith tracing, and handler function.

**Expected:** All lines show PASS, final message "All checks passed!".

## What Will NOT Be Done

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain unchanged.
- **No new features:** No conversation history handling (Module 3), image support, or additional error types beyond what's specified.
- **No LangSmith setup:** Tracing configuration is already in `.env`; we just return the right dict structure.
- **No model switching:** `MODEL_NAME` stays as "gemini-3.5-flash-lite".

## Implementation Order

1. Write the retry-decorated helper function that calls `genai.Client().models.generate_content()`
2. Implement `call_gemini()` body: timing, call helper, extract response data, build return dict
3. Add error handling to catch all exceptions after retries and raise `GeminiAPIError`
4. Run unit tests to verify retry logic and return structure
5. Run CLI test with real API to verify end-to-end flow
6. Run system check to verify all integrations work

# Requirements - Module 1: Gemini API Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a user's question to Google's Gemini API and return the reply with accurate token counts for cost tracking. The function must handle transient failures with automatic retries.

## Functional Requirements

### FR1: API Call
Call Google Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` ("gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, contents, and config are sent.

### FR2: Return Structure
Return a dict with three keys:
- `reply`: The text from the response (empty string if missing)
- `usage_metadata`: A dict with `input_tokens`, `output_tokens`, `total_tokens` (read from response's `prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: Time in seconds for the entire operation including retries

**Test:** `test_it_returns_the_answer` checks the reply field. `test_it_returns_the_real_token_counts` verifies exact token counts. `test_it_reports_how_long_the_call_took` checks duration is a non-negative number.

### FR3: Retry Logic
If `generate_content()` raises any exception, retry up to 3 attempts total. Use exponential backoff: wait 1 second before retry #2, up to 4 seconds before retry #3 (tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`).

**Test:** `test_a_failure_is_retried` verifies a single failure triggers one retry. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before giving up.

### FR4: Error Handling
After 3 failed attempts, raise `GeminiAPIError("Gemini unavailable after 3 attempts")`. Empty responses or missing token counts use safe defaults (empty string, zero) instead of failing.

**Test:** `test_it_gives_up_after_three_attempts` expects a `GeminiAPIError` after 3 failures. The live test (`test_live_gemini_answers`) confirms real API calls work.

## Guardrails

### G1: API Key Security
The API key is read from `.env` via `os.getenv("GEMINI_API_KEY")`. Code must never log, print, or write the key to any file. The existing `load_dotenv()` call at module import handles loading.

**Enforcement:** The key check at Finish stage scans staged files for leaked keys: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### G2: Accurate Token Counts
Token counts must come from the response's `usage_metadata` fields, never estimated or invented. LangSmith calculates costs from these numbers via the `@traceable` decorator.

**Enforcement:** `test_it_returns_the_real_token_counts` asserts exact values (12, 5, 17) from the fake client, proving counts aren't hardcoded or estimated.

### G3: Preserve Existing Code
Only the body of `call_gemini()` changes. The `@traceable` decorator, imports, `MODEL_NAME`, and all other files remain unchanged.

**Enforcement:** The locked test file and checklist verification ensure no other files are modified.

## Testing Strategy

**Unit tests** (`tests/test_module1.py`): Seven tests with a fake Gemini client verify call structure, retry logic, token counts, and duration reporting without needing an API key.

**Integration test** (`uv run ask.py`): Call the real Gemini API through the full stack (CLI → handler → client) to verify end-to-end flow and real token counts appear.

**System check** (`uv run check.py`): Validate all endpoints work, including POST /api/chat through the web UI's route.

Success means all unit tests pass, the CLI prints a real reply with token counts > 0, and check.py shows all PASS.

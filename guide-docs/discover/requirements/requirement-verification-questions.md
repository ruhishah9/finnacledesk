# Requirements Verification Questions - Module 1

## Question 1: Empty response handling
When Gemini returns a response but the text field is empty or missing, should the function:

A. Return an empty string `""` for the reply field (recommended)  
B. Retry the call, treating it as a failure  
C. Raise a `GeminiAPIError`  
D. Other (please describe)

**Recommended:** A - Return empty string, because the API succeeded; an empty answer is still a valid response from Gemini's perspective.

[Answer]:A

---

## Question 2: What exceptions trigger a retry?
The tests show `RuntimeError` being retried. Should retry logic catch:

A. All exceptions from the generate_content call (recommended)  
B. Only specific Google API exceptions (rate limit, server errors)  
C. Only RuntimeError  
D. Other (please describe)

**Recommended:** A - Catch all exceptions, because network issues, temporary API problems, and various Google API errors can all be transient and worth retrying.

[Answer]:A

---

## Question 3: Duration measurement scope
The duration field should measure:

A. Only the successful API call time (recommended)  
B. Total time including all retry attempts and waits  
C. Only the final attempt's time  
D. Other (please describe)

**Recommended:** B - Total time including retries, because the caller (handler.py) reports this to the user as "how long the AI call took," and that includes waiting through failures.

[Answer]:B

---

## Question 4: GeminiAPIError message content
When all retries fail, the GeminiAPIError message should:

A. Be a generic message like "Gemini unavailable after 3 attempts" (recommended)  
B. Include the last exception's details  
C. Count the number of attempts made  
D. Other (please describe)

**Recommended:** A - Generic message, because handler.py converts it to a user-friendly reply anyway, and including exception details might leak implementation info.

[Answer]:A

---

## Question 5: Token count validation
If the response's usage_metadata has unexpected values (None, negative, missing fields):

A. Use 0 for any missing/invalid token count (recommended)  
B. Raise a GeminiAPIError  
C. Retry the call  
D. Other (please describe)

**Recommended:** A - Use 0 as fallback, because the API call succeeded and we got a reply; missing token counts shouldn't block the user from getting their answer.

[Answer]:A

---

## Assumptions

1. **API key location:** The `GEMINI_API_KEY` environment variable is already set in `.env` and loaded by `load_dotenv()` at module import.

2. **Tenacity decorator usage:** We'll use tenacity's `@retry` decorator on a helper function rather than manual retry loops, keeping code clean and meeting the requirement for exponential backoff.

3. **LangSmith integration:** The existing `@traceable` decorator will automatically capture the returned dict's `usage_metadata` field for cost tracking; we just need to return the right structure.

4. **Model name:** `MODEL_NAME = "gemini-3.5-flash-lite"` is correct and doesn't need verification.

5. **Response structure:** Google's genai library returns a response object with `.text` for the reply and `.usage_metadata` namespace object with the three token count fields.

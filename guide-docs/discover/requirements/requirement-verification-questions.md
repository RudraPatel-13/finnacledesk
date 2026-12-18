# Module 1 - Requirements Verification Questions

## Question 1: What exceptions should trigger a retry?
When a call to Gemini fails, should we retry on:

A. Any exception at all  
B. Only network-related exceptions (timeouts, connection errors)  
C. Any RuntimeError (since the test uses RuntimeError to simulate failures)  
D. Other (please describe)

**Recommended:** C  
**Reason:** The test file uses `RuntimeError("503 The model is overloaded")` to simulate failures. Retrying on all exceptions catches transient issues like rate limits and overload.

[Answer]: C. Retry on any RuntimeError, including simulated 503 overload errors.


## Question 2: Should we log retry attempts?
When a call fails and we retry, should we:

A. Log nothing (silent retries)  
B. Log each retry attempt with the error message  
C. Log only the final failure after all retries  
D. Other (please describe)

**Recommended:** A  
**Reason:** The module requirements don't mention logging retries, and tenacity will handle the retry logic. We can keep it simple for Module 1.

[Answer]: A. Do not log individual retry attempts. Keep retries silent.


## Question 3: What should the GeminiAPIError message say?
After 3 failed attempts, we raise `GeminiAPIError`. The message should be:

A. "Gemini API failed after 3 attempts"  
B. Include the last error's details  
C. Just "Gemini call failed"  
D. Other (please describe)

**Recommended:** A  
**Reason:** Clear and concise. `handler.py` converts this into a user-friendly message, so technical details aren't needed.

[Answer]: A. Use exactly "Gemini API failed after 3 attempts".


## Question 4: What if the response has no text?
If Gemini's response object exists but has empty or no text, should we:

A. Return an empty string for "reply"  
B. Raise an exception  
C. Retry the call  
D. Other (please describe)

**Recommended:** A  
**Reason:** The function's docstring says `reply: the answer's text ("" if there is none)`, so returning empty string matches the spec.

[Answer]: A. Return an empty string ("") when the response has no text.


## Question 5: How precise should the duration be?
The duration field measures how long the call took. Should it:

A. Include only the actual API call time  
B. Include all retry attempts and wait times  
C. Be rounded to whole seconds  
D. Other (please describe)

**Recommended:** B  
**Reason:** The function's docstring says "the seconds the call took, including any retries", so we measure the total time from start to finish.

[Answer]: B. Include all API call attempts and retry waiting periods in the total duration.


## Assumptions

1. **Tenacity decorator placement:** We'll apply the `@retry` decorator from tenacity to an inner function that makes the actual Gemini call, so we can track total duration across all retries.

2. **Token count extraction:** We'll read `usage_metadata.prompt_token_count`, `.candidates_token_count`, and `.total_token_count` directly from the response, mapping them to `input_tokens`, `output_tokens`, and `total_tokens` in the returned dict.

3. **System instruction format:** The `GenerateContentConfig` takes `system_instruction` as a string parameter, which we pass through directly.

4. **Response text access:** We'll access the response text via the `.text` attribute, as shown in the test's `SimpleNamespace` mock.

5. **API key security:** The key comes from `os.getenv("GEMINI_API_KEY")` only. We never print, log, or write it anywhere.

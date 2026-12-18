# Module 1 Code Generation Plan

## Implementation Steps

### Step 1: Set up timing measurement
- [x] Add `start_time = time.time()` at the beginning of `call_gemini()`
- [x] This captures when the entire operation starts, before any API calls or retries

### Step 2: Define the inner function for the API call
- [x] Create an inner function `_make_call()` inside `call_gemini()`
- [x] This function will contain the actual Gemini API interaction
- [x] It will be wrapped by the retry decorator in the next step

### Step 3: Apply tenacity retry decorator to the inner function
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=2), reraise=True)` above `_make_call()`
- [x] This configures exactly 3 attempts with exponential backoff: 1 second after first failure, 2 seconds after second failure
- [x] `max=2` ensures the wait never exceeds 2 seconds (so we get 1s, 2s, not 1s, 2s, 4s)
- [x] `reraise=True` ensures the exception propagates after all retries fail

### Step 4: Implement the Gemini API call inside the inner function
- [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Make the call: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

### Step 5: Wrap the inner function call in try-except
- [x] Call `response = _make_call()` inside a try block
- [x] Catch any exception after all retries fail
- [x] In the except block, raise `GeminiAPIError("Gemini API failed after 3 attempts")`

### Step 6: Extract the reply text from the response
- [x] Get the text: `reply_text = getattr(response, "text", "")`
- [x] Using `getattr` with default `""` handles cases where response has no text attribute
- [x] This matches FR4: return empty string when response has no text

### Step 7: Extract token counts from response metadata
- [x] Read `usage = response.usage_metadata`
- [x] Create the usage dict: `{"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`
- [x] These are the real counts Gemini charges for, never estimated

### Step 8: Calculate total duration
- [x] Add `end_time = time.time()`
- [x] Calculate: `duration = end_time - start_time`
- [x] This includes all retry attempts and wait periods between them

### Step 9: Return the result dictionary
- [x] Return: `{"reply": reply_text, "usage_metadata": usage_dict, "duration": duration}`
- [x] This structure matches what the tests expect and what LangSmith's `@traceable` decorator reads

## Key Implementation Details

**Retry configuration explanation:**
- `stop_after_attempt(3)`: Try at most 3 times total
- `wait_exponential(multiplier=1, min=1, max=2)`: Wait 1 second after first failure, 2 seconds after second failure
- With multiplier=1 and min=1, the formula gives: 2^(attempt-1) seconds, capped by max=2
  - After attempt 1 fails: wait min(2^0, 2) = 1 second
  - After attempt 2 fails: wait min(2^1, 2) = 2 seconds
  - After attempt 3 fails: no wait, raise exception

**Why an inner function:**
The tenacity decorator needs to wrap the specific code that should be retried (the API call itself). By putting that in an inner function, we can measure the total duration from outside, which includes all retry attempts and waits.

**Error handling:**
Only the final exception after 3 attempts is caught and converted to `GeminiAPIError`. Individual retry attempts are silent (no logging), as per requirements.

## What We Are Not Changing
- The imports at the top of the file
- The `MODEL_NAME` constant
- The `GeminiAPIError` class
- The `@traceable` decorator on `call_gemini()`
- The function signature or docstring of `call_gemini()`
- Any other files in the project

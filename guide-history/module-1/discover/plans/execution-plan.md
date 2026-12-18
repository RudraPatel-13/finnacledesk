# Module 1 Execution Plan

## Scope
Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py`. All other files remain unchanged.

## Files to Modify

### 1. `gemini_client.py`
**What changes:** Fill the function body of `call_gemini()` (currently raises `NotImplementedError`).

**What stays the same:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature and docstring

**Implementation approach:**
- Create an inner function that makes the actual Gemini API call
- Apply tenacity's `@retry` decorator to the inner function with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=2)` to get 1s and 2s waits
- Wrap the retry logic in timing code to measure total duration
- Extract token counts from `response.usage_metadata`
- Return a dict with `reply`, `usage_metadata`, and `duration`

## Tests to Run

### Unit tests
Run `uv run pytest tests/test_module1.py` to verify:
- Function returns correct reply text
- Token counts match response metadata exactly
- Message and system instruction are sent correctly
- Duration is measured
- Failures trigger retries (1 failure → 2 attempts)
- After 3 failures, `GeminiAPIError` is raised

### Integration test via CLI
Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify:
- Real Gemini API call succeeds
- Response includes reply text
- Usage metadata shows token counts > 0

### Full system check
Run `uv run check.py` to verify:
- All endpoints work
- Gemini API responds
- LangSmith tracing configured
- Handler returns proper structure

## What We Will Not Do
- Modify any files other than `gemini_client.py`
- Change the locked test file `tests/test_module1.py`
- Add logging for retry attempts (keeping retries silent per requirements)
- Change library versions in `pyproject.toml`
- Add new dependencies
- Modify the `@traceable` decorator or its parameters

## Order of Work
1. Implement the retry logic with tenacity decorator
2. Implement the Gemini API call with proper client creation and configuration
3. Extract and map token counts from response
4. Measure total duration including retries
5. Run unit tests and fix any issues
6. Run integration test with real API
7. Run full system check

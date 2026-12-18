# Module 1 Requirements: The Gemini Call

## Goal
Implement `call_gemini()` to reliably send questions to Google's Gemini AI and return answers with accurate token usage data. The function must handle transient failures by retrying, and must report the real costs that Gemini charges.

## Functional Requirements

### FR1: Send question to Gemini and return the answer
The function accepts a message text and system instruction, calls Gemini's API, and returns the response text. If Gemini returns no text, the function returns an empty string.

**Test:** `test_it_returns_the_answer` checks that a successful call returns "Hello from Gemini."

### FR2: Report accurate token counts
The function reads token counts directly from Gemini's response metadata (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and returns them as `input_tokens`, `output_tokens`, and `total_tokens`. These numbers are never estimated or invented—LangSmith uses them to calculate cost.

**Test:** `test_it_returns_the_real_token_counts` verifies the returned counts match the response (12 input, 5 output, 17 total).

### FR3: Pass message and system instruction correctly
The function calls `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create the client, then uses `client.models.generate_content()` with the model name, message contents, and a `GenerateContentConfig` containing the system instruction.

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the sent request includes the correct model, message text, and system instruction.

### FR4: Retry transient failures up to 3 times
When a call raises `RuntimeError` (simulating overload or rate limits), the function retries. It makes at most 3 attempts total, with exponential backoff between attempts: 1 second after the first failure, 2 seconds after the second failure. No wait occurs after the third attempt since we give up. Retries are silent—no logging. If all 3 attempts fail, the function raises `GeminiAPIError` with the message "Gemini API failed after 3 attempts".

**Test:** `test_a_failure_is_retried` verifies one failure is retried successfully. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising `GeminiAPIError`.

### FR5: Measure total duration including retries
The function records the time from start to finish, including all retry attempts and wait periods between them. This gives an accurate picture of how long the user waited for an answer.

**Test:** `test_it_reports_how_long_the_call_took` checks that the returned duration is a number >= 0.

## Guardrails

### G1: API key security
The API key comes only from `os.getenv("GEMINI_API_KEY")`, which reads `.env`. The key is never printed to logs, terminal output, or written into any file. Code review and the final key check (`git grep --cached`) enforce this.

**Test:** Manual review of code and staged files before commit.

### G2: LangSmith tracing preserved
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. LangSmith reads token counts from the `usage_metadata` dict the function returns, so the structure must match what LangSmith expects.

**Test:** `uv run check.py` includes a LangSmith configuration check.

### G3: Locked test compatibility
The implementation must pass all tests in the locked `tests/test_module1.py` without modifying that file. The tests use a fake Gemini client, so the implementation must work with both the fake (for testing) and real Gemini API.

**Test:** `uv run pytest tests/test_module1.py` must show all tests passed (live test skipped).

## Success Criteria

The module is complete when:

1. All tests pass: `uv run pytest tests/test_module1.py` shows "passed" for all non-live tests
2. Real Gemini call works: `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with token counts > 0
3. Full system check passes: `uv run check.py` shows PASS for every line
4. No keys in staged files: `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` returns nothing

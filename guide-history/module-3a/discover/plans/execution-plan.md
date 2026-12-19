# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool function.

**Why:** This is the MCP server where all tools live. The existing `search_handbook` tool shows the pattern to follow.

**Changes:**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` to enforce zero inputs
- Add a function `get_my_expense_claims()` decorated with `@mcp.tool()`
- Read CSV from `data/expense_claims.csv` using Python's csv module
- Filter claims by `asker_id` from `ctx.request_context.meta`
- Sort by `expense_date` descending
- Return JSON list of claim dictionaries
- Log the call to stderr using `logger.info()`

## Files Not Changing

- `mcp_runtime.py` — already passes `asker_id` in `_meta`
- `tests/test_module3a.py` — locked test file
- `data/expense_claims.csv` — given data file
- `data/employees.csv` — given data file (not used by this tool)
- `pyproject.toml` — dependencies already correct

## Tests to Run

### 1. Unit tests
**Command:** `uv run pytest tests/test_module3a.py`

**Expected:** All 7 tests pass

### 2. Manual tool check as E017
**Command:** `uv run tools_check.py --as E017`

**Expected:** Shows claim EXP-0033 only (E017's one claim)

### 3. Manual tool check as E012
**Command:** `uv run tools_check.py --as E012`

**Expected:** Shows claims EXP-0031 and EXP-0027 (E012's two claims, newest first)

### 4. Code quality check
**Command:** `uv run check.py`

**Expected:** Every line passes (no style, import, or structure issues)

## What We're Not Doing

- Not adding a web UI for claims (module 3b will integrate this into the chat page)
- Not caching the CSV data (read fresh on every call for simplicity)
- Not adding filters for date range, status, or category
- Not validating CSV structure (assume the data file is well-formed)
- Not adding authentication or authorization (the desk already knows who is asking)

## Implementation Order

1. Add the empty input model `GetMyExpenseClaimsInput`
2. Write the tool function with proper decorator and docstring
3. Read and parse the CSV file
4. Filter claims by asker_id
5. Sort by expense_date descending
6. Convert to JSON and return
7. Run all four test commands

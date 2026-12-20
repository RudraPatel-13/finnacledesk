# Execution Plan: Module 5

## Files to Change

### 1. `links.py`
Fill in the four empty functions: `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

**Order:**
1. **sign()** — The foundation: computes HMAC-SHA256 and returns 64 hex characters.
2. **make_token()** — Calls `sign()` to assemble the token.
3. **check_token()** — Validates form, recomputes the signature with `sign()`, compares with `hmac.compare_digest()`, and checks expiry.
4. **record_decision()** — The guarded UPDATE that enforces "first click wins."

**Why this order:** Each function builds on the previous one. The tests call them in the same dependency order, so we can verify as we go.

## Tests to Run

### Module 5 tests (locked)
- `uv run pytest tests/test_module5.py` — All nine tests in the locked test file must pass.

### All earlier tests
- `uv run pytest` — Every test from modules 1-4 must still pass.

### Terminal commands
- `uv run approvals.py list` — Shows waiting claims with their signed Approve and Reject links.
- `uv run approvals.py decide "<link>"` — Decides a claim; running it twice shows "Decision already recorded."

### Code quality
- `uv run check.py` — Every line must pass (formatting, imports, type hints).

## What We Will Not Do

- We will not change the given files: `approvals.py`, `approval_pages.py`, or the locked `tests/test_module5.py`.
- We will not add new files except possibly an extra test file (not required for this module).
- We will not add imports beyond `hmac`, `hashlib`, `sqlite3`, and `re` (which are already imported or needed).
- We will not add logging, error messages, or docstring changes to the four functions.

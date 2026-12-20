# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Implement `sign()`
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Implement `sign(payload: str, key: bytes) -> str`
  - [x] Encode the payload string to UTF-8 bytes
  - [x] Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
  - [x] Convert the digest to hexadecimal with `.hexdigest()`
  - [x] Return the 64-character lowercase hex string

### Step 2: Implement `make_token()`
- [x] Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
  - [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
  - [x] Call `sign(payload, key)` to get the signature
  - [x] Return `f"{payload}.{signature}"`

### Step 3: Implement `check_token()`
- [x] Import `re` at the top of `links.py` for regex pattern matching
- [x] Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
  - [x] Split the token by dots; if not exactly 4 parts, return `("invalid", "", "")`
  - [x] Extract `claim_id`, `decision`, `expires_at_str`, `signature` from the parts
  - [x] Validate the claim_id matches pattern `EXP-\d+` (use `re.fullmatch`); if not, return invalid
  - [x] Validate the decision is "approve" or "reject"; if not, return invalid
  - [x] Validate the expires_at_str is all digits; if not, return invalid
  - [x] Convert expires_at_str to int
  - [x] Validate the signature is exactly 64 characters and all lowercase hex (0-9, a-f); if not, return invalid
  - [x] Rebuild the payload: `f"{claim_id}.{decision}.{expires_at_str}"`
  - [x] Compute the expected signature: `expected = sign(payload, key)`
  - [x] Compare signatures with `hmac.compare_digest(signature, expected)`; if they don't match, return `("invalid", "", "")`
  - [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
  - [x] Return `("ok", claim_id, decision)`

### Step 4: Implement `record_decision()`
- [x] Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
  - [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - [x] Pass parameters: `(new_status, claim_id)`
  - [x] Get the row count from the cursor: `cursor.rowcount`
  - [x] Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)

### Step 5: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` and confirm all earlier tests still pass
- [x] Run `uv run approvals.py list` and verify it shows waiting claims with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it records the decision
- [x] Run the same decide command again and verify it prints "Decision already recorded"
- [x] Run `uv run check.py` and confirm all checks pass

## Critical Requirements

**Security:**
- Signatures must be compared with `hmac.compare_digest()`, never with `==`, to prevent timing attacks
- The WHERE clause in `record_decision()` must include `status = 'manager_review'` to enforce "first click wins"

**Transaction handling:**
- `record_decision()` does NOT call `conn.commit()`; the caller (`approvals.py`) manages the transaction

**Validation:**
- Claim IDs must match the pattern `EXP-\d+` (uppercase EXP, dash, one or more digits)
- Decisions must be exactly "approve" or "reject" (lowercase)
- Expiry must be digits only (checked as a string before converting to int)
- Signatures must be exactly 64 lowercase hexadecimal characters

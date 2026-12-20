# Requirements: Module 5 - Signed Links and First Click Wins

## Goal

Fill in four functions in `links.py` so the manager can approve or reject claims through signed links. Each link carries an HMAC-SHA256 signature that prevents forgery, and a guarded database UPDATE ensures that only the first click is recorded, even if two decisions arrive at the same moment.

## Functional Requirements

### FR1: Cryptographic Signature (sign)
The `sign()` function computes an HMAC-SHA256 signature of a payload string using a secret key. The signature is returned as exactly 64 lowercase hexadecimal characters. This signature proves that only someone holding the secret key could have created the token.

**How it will be tested:** The locked test `test_the_signature_is_hmac_sha256_in_hex()` checks that the signature for a known payload and key matches the expected hash, that different payloads produce different signatures, and that all characters are lowercase hex digits (0-9, a-f).

### FR2: Token Creation (make_token)
The `make_token()` function assembles a token in the form `claim_id.decision.expiry.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots. A manager who opens this token's link can approve or reject the claim before the expiry time.

**How it will be tested:** The locked test `test_a_good_link_works()` checks that the token has exactly three dots, starts with the claim_id and decision, and is accepted by `check_token()`.

### FR3: Token Validation (check_token)
The `check_token()` function validates a token's form, signature, and expiry. It returns a tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

- **Invalid:** The token doesn't have exactly four parts (three dots), the claim_id doesn't match the pattern `EXP-\d+`, the decision isn't "approve" or "reject", the expiry isn't digits, the signature isn't 64 hex characters, or the signature doesn't match the payload. For invalid tokens, return empty strings for claim_id and decision.
- **Expired:** The token's form and signature are correct, but `now >= expires_at`. Return the claim_id and decision so the user knows which link expired.
- **OK:** Everything is valid and not expired.

Signatures are compared with `hmac.compare_digest()`, not `==`, so the time taken doesn't reveal how much of a forged signature matched.

**How it will be tested:** The locked tests check that a valid token returns "ok", that changing any character (in the signature, decision, claim_id, or expiry) returns "invalid", that a token signed with a different key is refused, that badly formed tokens are refused, and that a token at or after its expiry is "expired".

### FR4: First Click Wins (record_decision)
The `record_decision()` function records the manager's decision (approved or rejected) only if the claim's status is still `manager_review`. It uses one guarded UPDATE:

```sql
UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'
```

The row count tells whether this click was first: 1 means the update succeeded (first click), 0 means the status was already changed (second click). The function returns `True` if the update changed a row, `False` otherwise. It does not commit; `approvals.py` runs it inside its own transaction.

**How it will be tested:** The locked tests check that the first click records the decision and returns `True`, a second click (even with a different decision) changes nothing and returns `False`, and a claim that isn't waiting is never changed.

## Guardrails

**G1: Links cannot be forged.**  
Every token's signature is HMAC-SHA256, computed over `claim_id.decision.expiry` with a secret key stored in `data/approval.key` (which never leaves `approvals.py` and is never logged or committed). Changing even one character in the claim_id, decision, or expiry breaks the signature. The code enforces this by: (1) computing the signature in `sign()` with Python's `hmac` module, (2) rebuilding the payload in `check_token()` and comparing the signatures with `hmac.compare_digest()`, which resists timing attacks.

**G2: Only the first decision is recorded.**  
If the manager clicks Approve twice, or Approve and then Reject, only the first click counts. Two clicks arriving at the same moment will not both succeed. The code enforces this with one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. The database processes one UPDATE at a time; the first one changes the status from `manager_review` to `approved` or `rejected`, so the second one's WHERE clause matches zero rows.

**G3: The secret key is never exposed.**  
The key in `data/approval.key` is never printed, logged, or committed to version control. It is already in `.gitignore`. The functions in `links.py` receive the key as a parameter from `approvals.py` and use it only to compute or verify signatures.

## What We Will Not Do

- We will not add web endpoints or change the manager's pages; `approval_pages.py` is given.
- We will not change how the key is stored or loaded; `approvals.py` handles that.
- We will not add logging or error messages to the four functions; they return structured values that the caller interprets.
- We will not validate that a claim_id exists in the database inside `check_token()`; `approvals.py` does that after the token is valid.

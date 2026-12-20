# Requirement Verification Questions: Module 5

## Assumptions

Based on the given files and the locked tests, I'm making these assumptions:

1. **Token format is fixed:** `claim_id.decision.expiry.signature` where signature is exactly 64 lowercase hex characters.
2. **Valid claim IDs match the pattern `EXP-\d+`** (like EXP-0035).
3. **Valid decisions are exactly "approve" or "reject"** (lowercase).
4. **The expiry is a Unix timestamp** (seconds since 1970, UTC), stored as an integer.
5. **The signature is computed over the UTF-8 bytes of "claim_id.decision.expiry"** (the first three parts joined with dots).
6. **A link is expired when `now >= expires_at`** (at or after the expiry time).
7. **record_decision() sets `decided_by` to exactly 'manager'** (the string 'manager', not the manager's ID or name).

## Questions

### Question 1: What should `check_token()` return for a token that has the right form but an expiry that isn't a valid integer?

For example, `EXP-0035.approve.notanumber.` followed by 64 hex characters.

**A.** Return `("invalid", "", "")` because the expiry must be digits.  
**B.** Return `("expired", "EXP-0035", "approve")` and treat it as expired.  
**C.** Raise a ValueError.  
**D.** Other (please describe).

**Recommended: A** — The docstring says "the expiry is digits," so a non-numeric expiry means the token is invalid.

[Answer]: A

---

### Question 2: Should `check_token()` validate that the claim_id looks like `EXP-\d+`, or just extract whatever is before the first dot?

**A.** Validate the claim_id pattern; return invalid if it doesn't match `EXP-\d+`.  
**B.** Accept any claim_id as long as the token has four parts; `approvals.py` will handle invalid IDs.  
**C.** Other (please describe).

**Recommended: A** — The docstring says "claim IDs look like EXP-0035," and the locked tests check this, so we should enforce the pattern.

[Answer]: A

---

### Question 3: What should `check_token()` do if the signature is 64 characters but contains non-hex characters (like `g` or `Z`)?

**A.** Return `("invalid", "", "")` because the signature must be 64 hex characters.  
**B.** Try to compare it anyway with `hmac.compare_digest`; it will fail the comparison.  
**C.** Other (please describe).

**Recommended: A** — The docstring says "the signature is 64 hex characters," so we should validate this explicitly.

[Answer]: A

---

### Question 4: If a token's signature is correct but it has fewer or more than exactly four parts (not three dots), what should `check_token()` return?

For example, `EXP-0035.approve` (too few) or `EXP-0035.approve.1800172800.abc.def` (too many).

**A.** Return `("invalid", "", "")` for any token that doesn't have exactly three dots (four parts).  
**B.** Try to parse it anyway, taking the first three parts as the payload.  
**C.** Other (please describe).

**Recommended: A** — The token contract is strict: exactly `claim_id.decision.expiry.signature`.

[Answer]: A

---

### Question 5: Should `record_decision()` validate that `new_status` is one of the expected values ("approved" or "rejected")?

**A.** Yes, raise a ValueError if `new_status` is not "approved" or "rejected".  
**B.** No, just write whatever `new_status` is passed; `approvals.py` guarantees it's correct.  
**C.** Other (please describe).

**Recommended: B** — The function's contract doesn't mention validation, and `approvals.py` (the given file) always passes the correct status from the `DECISIONS` dictionary.

[Answer]: B

---

### Question 6: What should `sign()` return for an empty payload string?

**A.** Return the HMAC of the empty string (a valid 64-character hex signature).  
**B.** Raise a ValueError because the payload shouldn't be empty.  
**C.** Other (please describe).

**Recommended: A** — The docstring doesn't forbid an empty payload, and HMAC is well-defined for empty input.

[Answer]: A

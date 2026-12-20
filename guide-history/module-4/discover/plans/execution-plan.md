# Execution Plan: Module 4

## Files to change

### 1. `claim_rules.py`
**What changes:** Fill in `decide_claim(claim, rules, earlier_claims, today)` function.

**What it does:** Implements three finance rule checks in pure Python:

1. **Build duplicate detection set**: Create a set of (normalized_vendor, expense_date) tuples from `earlier_claims`. Normalize vendors by converting to uppercase and collapsing/stripping whitespace: `" ".join(vendor.upper().split())`.

2. **Check FIN-001 (meal limit)**: Look up `claim["grade"]` in `rules["meal_limit"]`. If grade exists and `claim["amount"] <= limit`, check passes. Otherwise fails. Record what was compared (e.g., "₹2,600 against limit of ₹2,500 for grade 3").

3. **Check FIN-003 (deadline)**: Parse `claim["expense_date"]` to `datetime.date` using `date.fromisoformat()`. Calculate age in days: `(today - expense_date).days`. If age <= `rules["max_age_days"]`, check passes. Otherwise fails. Record what was compared (e.g., "Expense date 2026-11-08 is 31 days old (max 30)").

4. **Check FIN-008 (duplicate)**: Normalize claim's vendor the same way. Look up `(normalized_vendor, claim["expense_date"])` in the duplicate set. If found, check fails. Otherwise passes. Record what was compared (e.g., "Vendor 'Cafe Aroma' on 2026-12-07").

5. **Decide outcome**: 
   - If FIN-008 failed: return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
   - Else if FIN-003 failed: return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
   - Else if all three passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`
   - Else (FIN-001 failed or any issue): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`

**Why this approach:** 
- Building the duplicate set once makes each duplicate check O(1), efficient even with many claims
- Parsing dates to `datetime.date` objects gives correct arithmetic (handles month boundaries, leap years)
- Normalizing with `" ".join(vendor.upper().split())` handles multiple spaces and case in one step
- Checking all three rules and recording results gives visibility into what was verified
- Decision priority (duplicate > deadline > all-pass > manager-review) matches the test expectations

## Tests to run

1. `uv run pytest tests/test_module4.py` - All 13 locked tests must pass
2. `uv run pytest` - All earlier module tests must still pass
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - Should show "Approved automatically (AUTO-001)"
4. `uv run check.py` - All checks must pass

## What we will not do

- Add AI calls or external data fetches (the function is pure)
- Change the function signature or return structure (it's the contract with the caller)
- Add validation for malformed inputs like negative amounts (the caller validates)
- Implement other Finance rules beyond these three (FIN-005, FIN-007 etc. aren't in this module)
- Change any given files (`claim_decision.py`, test file, etc.)

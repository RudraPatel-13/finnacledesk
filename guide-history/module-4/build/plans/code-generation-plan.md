# Code Generation Plan: Module 4

## claim_rules.py - decide_claim() implementation

### Setup and duplicate detection
- [x] Import `datetime.date` (already imported at top of file)
- [x] Create helper function `normalize_vendor(vendor: str) -> str` that returns `" ".join(vendor.upper().split())`
- [x] Build duplicate set: iterate through `earlier_claims`, normalize each vendor, create set of `(normalized_vendor, claim["expense_date"])` tuples
- [x] Initialize empty `checks` list to collect all three check results

### Check FIN-001: Meal limit by grade
- [x] Get grade from `claim["grade"]`
- [x] Try to get limit from `rules["meal_limit"].get(grade)`
- [x] If limit exists: check passes if `claim["amount"] <= limit`
- [x] Build "checked" string: format amount and limit with rupee symbol (e.g., "₹2,600 against limit of ₹2,500 for grade 3")
- [x] If no limit for grade: check fails, "checked" shows grade has no limit
- [x] Append check dict to `checks`: `{"rule_id": "FIN-001", "name": "Meal limit", "checked": "...", "passed": True/False}`

### Check FIN-003: 30-day deadline
- [x] Parse `claim["expense_date"]` to date with `date.fromisoformat(claim["expense_date"])`
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check passes if `age <= rules["max_age_days"]`
- [x] Build "checked" string showing expense date, age, and max age (e.g., "Expense date 2026-11-08 is 31 days old (max 30)")
- [x] Append check dict to `checks`: `{"rule_id": "FIN-003", "name": "Within deadline", "checked": "...", "passed": True/False}`

### Check FIN-008: Duplicate detection
- [x] Normalize claim's vendor with `normalize_vendor(claim["vendor"])`
- [x] Create lookup key: `(normalized_vendor, claim["expense_date"])`
- [x] Check passes if key NOT in duplicate set
- [x] Build "checked" string showing vendor and date being checked (e.g., "Vendor 'Cafe Aroma' on 2026-12-07 against earlier claims")
- [x] Append check dict to `checks`: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "...", "passed": True/False}`

### Decision logic with priority
- [x] Check if FIN-008 (duplicate) failed: if so, return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Check if FIN-003 (deadline) failed: if so, return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Check if all three checks passed: if so, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
- [x] Otherwise (limit failed or other issue): return `{"decision": "manager_review", "decided_by": "", "checks": checks}`

## Verification

- [x] Run `python -m pytest tests/test_module4.py -v` and confirm all 11 tests pass
- [x] Run `python -m pytest -v` and confirm all 43 earlier module tests still pass
- [x] Run `python ask.py --receipt receipts/RC-14.png --as E012` and verify receipt is read
- [x] Run `python ask.py "Yes, file it" --as E012` and verify decision is "Approved automatically (AUTO-001)"
- [x] Run `python check.py` and verify all checks pass

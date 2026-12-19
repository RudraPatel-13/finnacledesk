"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def normalize_vendor(vendor: str) -> str:
    """Normalize vendor name by converting to uppercase and collapsing whitespace."""
    return " ".join(vendor.upper().split())


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build duplicate detection set
    duplicate_set = {
        (normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    checks = []
    
    # Check FIN-001: Meal limit by grade
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    
    if limit is not None:
        fin001_passed = claim["amount"] <= limit
        checked_str = f"₹{claim['amount']:,.2f} against limit of ₹{limit:,.2f} for grade {grade}".replace(".00", "")
    else:
        fin001_passed = False
        checked_str = f"Grade '{grade}' has no known meal limit" if grade else "No grade on file for employee"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": checked_str,
        "passed": fin001_passed
    })
    
    # Check FIN-003: 30-day deadline
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within deadline",
        "checked": f"Expense date {claim['expense_date']} is {age_days} days old (max {max_age})",
        "passed": fin003_passed
    })
    
    # Check FIN-008: Duplicate detection
    normalized_vendor = normalize_vendor(claim["vendor"])
    lookup_key = (normalized_vendor, claim["expense_date"])
    fin008_passed = lookup_key not in duplicate_set
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"Vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims",
        "passed": fin008_passed
    })
    
    # Decision logic with priority
    if not fin008_passed:
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    if not fin003_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    if fin001_passed and fin003_passed and fin008_passed:
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
    
    # Anything else (limit check failed or other issue) goes to manager
    return {"decision": "manager_review", "decided_by": "", "checks": checks}

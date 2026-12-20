# Requirements Verification Questions

## Question 1: Date comparison approach
When checking if an expense is within the 30-day deadline, should the code:
- **A. Parse expense_date string to datetime.date, compare with today as date objects** ✓ Recommended
- B. Parse and compare as timestamps
- C. Convert both to strings and compare lexicographically
- D. Other (please describe)

**Why A:** The rules specify "Compare dates as dates (datetime.date), never as text." Date objects give clear arithmetic (today - expense_date gives days), and avoid ambiguities around time zones or string formats.

[Answer]: A

---

## Question 2: Vendor normalization for duplicate detection
When normalizing vendor names to find duplicates, should the code:
- **A. Convert to uppercase and collapse multiple spaces to single spaces** ✓ Recommended
- B. Also strip leading/trailing spaces
- C. Also remove punctuation
- D. Other (please describe)

**Why A with B:** The docstring says "ignoring capitals and extra spaces" and shows "Cafe  Aroma" matching "CAFE AROMA". Stripping leading/trailing spaces handles the test's "Cafe  Aroma " (trailing space). Removing punctuation isn't mentioned and could cause false matches.

[Answer]: A and B

---

## Question 3: Order of rule checks
The docstring says "in this order" for the three rules. Should the code:
- **A. Check all three rules, record all results, then decide based on the first failure in order** ✓ Recommended
- B. Stop checking after the first failure
- C. Check duplicates first, then deadline, then limit (reverse order)
- D. Other (please describe)

**Why A:** The function returns all checks with passed/failed status. Testing shows all checks appear in the results. We check all three, then decide the outcome based on priority: duplicate beats deadline, both beat limit.

[Answer]: A

---

## Question 4: Handling unknown grades
When the employee's grade is empty string or not in the meal_limit dict, should the code:
- **A. Mark FIN-001 check as failed, decision becomes "manager_review" with decided_by ""** ✓ Recommended
- B. Use a default limit (e.g., lowest grade)
- C. Mark check as passed but still route to manager_review
- D. Other (please describe)

**Why A:** The docstring says "anything not clearly fine goes to 'manager_review', never to 'approved'" and gives "a grade with no limit on the rule card" as an example. No limit means we can't verify the rule passed, so it fails.

[Answer]: A

---

## Question 5: Decision priority when multiple rules fail
If both duplicate check and deadline check fail, the decision should be:
- **A. "refused" with decided_by "FIN-008" (duplicate has priority)** ✓ Recommended
- B. "refused" with decided_by showing both rule IDs
- C. "refused" with decided_by "FIN-003" (deadline, in document order)
- D. Other (please describe)

**Why A:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks that when both fail, decided_by is "FIN-008". Duplicate detection is the highest priority refusal.

[Answer]: A

---

## Question 6: Check "checked" field format
The "checked" field in each check dict should contain:
- **A. A plain English description of what was compared, e.g., "₹2,600 against limit of ₹2,500 for grade 3"** ✓ Recommended
- B. Just the numbers/values, e.g., "2600 vs 2500"
- C. A technical description, e.g., "claim.amount > rules.meal_limit[grade]"
- D. Other (please describe)

**Why A:** The test checks that `check["checked"]` exists and is not empty. The field should be human-readable for display in the UI, showing what was compared in clear terms an employee can understand.

[Answer]: A

---

## Assumptions
1. The expense_date in the claim dict is a string in YYYY-MM-DD format that needs parsing to datetime.date.
2. The earlier_claims list may be empty (a first-time claimant).
3. Building the duplicate set once at the start is acceptable overhead (not recomputing per claim).
4. A claim exactly 30 days old passes; 31 days old fails (the boundary is "at most max_age_days").
5. All amounts are non-negative numbers (the data doesn't have negative claims).
6. The function should not raise exceptions for malformed input - if grade is missing or date unparseable, treat it as a failed check.

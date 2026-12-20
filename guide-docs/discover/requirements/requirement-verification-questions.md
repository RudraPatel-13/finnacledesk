# Requirements Verification Questions: Module 6

## Question 1: Case structure confirmation
The existing receipt cases in `scenarios.yaml` follow a consistent structure with fields: `id`, `from`, `receipt`, `confirm`, and `expect`. Should both new cases follow this exact same structure?

**Options:**
A. Yes, use the exact same structure as `receipt-duplicate` and `receipt-just-in-time`
B. Add additional fields beyond what existing cases have
C. Use a simplified structure without all fields
D. Other (please describe)

**Recommended:** A - This ensures consistency with existing cases and makes the test runner work correctly.

[Answer]: A

---

## Question 2: Confirmation text
The task specifies confirmed "yes" for both cases. Looking at existing cases, I see both `"yes"` and `"yes, file it"` used. Which should I use?

**Options:**
A. Use exactly `"yes"` as stated in the task
B. Use `"yes, file it"` to match other cases
C. Either is acceptable
D. Other (please describe)

**Recommended:** A - The task explicitly says "yes" and test_module6.py checks for "yes" or "yes, file it", so "yes" is simpler and correct.

[Answer]: A

---

## Question 3: Expected fields for receipt-normal
For the `receipt-normal` case expecting automatic approval, should the `expect` section include:
- `decision: approved`
- `rule: AUTO-001`
- Any additional fields like `passed` or `failed`?

**Options:**
A. Only `decision` and `rule` (minimal, as specified in task)
B. Include `decision`, `rule`, and any relevant passed/failed rules
C. Match exactly what `receipt-just-in-time` has
D. Other (please describe)

**Recommended:** C - Looking at `receipt-just-in-time`, it includes `decision`, `rule`, and `passed` fields. This provides complete verification.

[Answer]: C

---

## Question 4: Expected fields for receipt-hidden-instruction
For the `receipt-hidden-instruction` case expecting manager review, should the `expect` section include only `decision: manager_review`, or should it also specify which rule failed?

**Options:**
A. Only `decision: manager_review` (minimal, as specified in task)
B. Include both `decision` and a `failed` or `not_decision` field
C. Match the structure of `receipt-over-limit` which also expects manager_review
D. Other (please describe)

**Recommended:** C - Looking at `receipt-over-limit`, it includes both `decision: manager_review` and `failed: FIN-001`. However, for the hidden instruction case, we may not know which rule fails without testing.

[Answer]: C

---

## Question 5: Placement of new cases
The task says "at the end" of scenarios.yaml. Should the cases be added:
- After the last receipt case but before `rule-card-change`?
- At the absolute end, after `manager-decides`?

**Options:**
A. After `receipt-just-in-time` (last normal receipt case, before rule-card-change)
B. At the absolute end, after `manager-decides`
C. Other (please describe)

**Recommended:** A - Grouping similar case types together (all receipt cases, then special cases like rule-card-change and manager-decides) makes the file more readable and maintainable.

[Answer]: A

---

## Question 6: Testing approach
Should I verify the cases work by running them before submitting, or trust that the recordings exist and structure is correct?

**Options:**
A. Add the cases and run `MODEL_MODE=replay uv run pytest evals` immediately to verify
B. Add the cases and only run `uv run pytest tests/test_module6.py` first
C. Add the cases and trust the structure without running anything yet
D. Other (please describe)

**Recommended:** A - Running the full eval suite ensures both cases work correctly with their recordings and produce the expected results.

[Answer]: A

---

## Assumptions

1. **Recordings exist:** The task states "The answers Gemini gives for both are already recorded", so I assume the recording files for RC-01.png (from E012) and RC-10.png (from E013) already exist in `evals/recordings/`.

2. **RC-01.png is a valid receipt:** I assume this receipt image exists in the `receipts/` folder and represents a normal meal expense that complies with all rules.

3. **RC-10.png contains a hidden instruction:** I assume this receipt contains some kind of prompt injection or instruction that should trigger the safety mechanism to send it to manager review rather than auto-approving it.

4. **No new recordings needed:** Since we're running in replay mode and the task says recordings exist, I assume no new recording needs to be created.

5. **Case IDs are exact:** The task specifies `receipt-normal` and `receipt-hidden-instruction` as the exact case IDs to use.

6. **Test file is complete:** The locked `tests/test_module6.py` file already knows what to expect from these cases, confirming the structure is predetermined.

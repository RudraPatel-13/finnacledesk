# Requirement Verification Questions

## Question 1: Error handling for missing asker
When the tool is called with no `asker_id` in the request meta, what error message should be returned?

A. "Missing asker_id in request metadata"  
B. "Unauthorized: asker_id is required"  
C. "Cannot retrieve claims without knowing who is asking"  
D. Other (please describe)

**Recommended:** C — It's clearest for the model to understand why the call failed.

[Answer]:C

## Question 2: Unknown employee handling
When an employee ID is provided (like "E999") but doesn't exist in the data, should the tool:

A. Return an empty list (no claims found)  
B. Raise an error saying the employee doesn't exist  
C. Log a warning and return an empty list  

**Recommended:** A — The test expects an empty list for unknown employees, and it matches how search tools typically work (no results found).

[Answer]:A

## Question 3: Date format in returned claims
The success criteria says dates should be "YYYY-MM-DD". Should the tool:

A. Return the date strings exactly as they appear in the CSV (they're already YYYY-MM-DD)  
B. Parse and reformat them to ensure YYYY-MM-DD format  
C. Convert them to ISO 8601 with time (YYYY-MM-DDTHH:MM:SSZ)  

**Recommended:** A — The CSV already has the right format, and the test checks for "2026-12-07" exactly.

[Answer]:A

## Question 4: Amount format in returned claims
Should the amount field be:

A. Returned as a number (integer or float)  
B. Returned as a string with "₹" symbol (e.g., "₹4200")  
C. Returned as a number, described in the tool description as "rupees"  

**Recommended:** C — Keeps the data structured (numbers for calculations), while the description tells the model it's in rupees.

[Answer]:C

## Question 5: CSV parsing and caching
Should the tool:

A. Read and parse the CSV file on every call  
B. Cache the parsed claims in memory and reload only if the file changes  
C. Load the CSV once when the server starts  

**Recommended:** A — Simplest for a learning module; production systems would cache, but here we want transparency.

[Answer]:A

## Assumptions

I'm making these assumptions unless you say otherwise:

1. **All CSV fields are returned:** Every column in `expense_claims.csv` becomes a field in the returned JSON (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on).

2. **Sorting by expense_date:** "Newest first" means sorting by the `expense_date` field in descending order. If two claims have the same expense_date, their relative order doesn't matter.

3. **Empty decided_by field:** Some claims have an empty `decided_by` (like EXP-0033). The tool returns this as an empty string, not null.

4. **CSV location:** The tool reads `data/expense_claims.csv` relative to the project root (the same folder as `server.py`'s parent).

5. **No validation of CSV schema:** If the CSV is malformed or missing expected columns, the tool can fail with a Python exception (we won't add defensive error handling for data corruption).

6. **Logging:** The tool logs each call to stderr with the asker_id, following the pattern of `search_handbook`.

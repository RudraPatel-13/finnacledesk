**Question 1 — Rule text boundaries**

[Answer]: C. The text starts after the rule heading and any blank lines. The heading itself is excluded. Leading and trailing whitespace must be trimmed.

**Question 2 — Handling malformed rules**

[Answer]: B. Include a valid rule ID and title even if its text is empty. Skip sections without a valid rule ID. Do not invent content.

**Question 3 — Search result ordering**

[Answer]: A. Keep ChromaDB's order, with the best match first. Preserve ChromaDB's order when scores are equal. If the index has not been built, open_collection() must raise a clear error asking to run `uv run build_index.py`. search() must not catch or hide this error.

**Question 4 — Score clamping**

[Answer]: A. Calculate the score as 1 minus the cosine distance returned by ChromaDB, then clamp it between 0 and 1 using `max(0.0, min(1.0, score))`.

**Question 5 — Rule ID matching**

[Answer]: B. Match exact uppercase rule IDs only, using the given RULE_ID pattern. Do not perform case-insensitive matching.

**Question 6 — Duplicate rule IDs**

[Answer]: A. Return each rule ID only once, preserving the order in which it first appears in the reply. Use plain Python without any AI call. Only return IDs that exist in the passages returned by search.
# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text: str) -> list[dict]`

**What changes:** Fill the function body (currently raises `NotImplementedError`)

**How it works:**
- Use the given `RULE_ID_PATTERN` to find all matches in the cleaned text
- For each match, extract: rule_id (group 1), title (group 2), and the starting position
- Calculate each rule's text: from the end of its heading to the start of the next heading (or end of document)
- Trim leading/trailing whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts in handbook order

**Lines affected:** Lines 102-114 (the function body)

---

### 2. `handbook_search.py`
**Function:** `search(question: str) -> List[dict]`

**What changes:** Fill the function body (currently raises `NotImplementedError`)

**How it works:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the ChromaDB collection (let it raise error if index missing)
- Query the collection with the vector, requesting TOP_K results
- For each result, extract metadata and calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- Return list of passage dicts with rule_id, title, text, source, and score

**Lines affected:** Lines 51-59 (the function body)

---

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What changes:** Fill the function body (currently raises `NotImplementedError`)

**How it works:**
- Build a set of rule IDs from the passages for fast lookup
- Use the given `RULE_ID` regex to find all matches in the reply, preserving order
- Filter to keep only IDs that exist in the passages set
- Deduplicate while preserving first occurrence order
- Return the filtered list

**Lines affected:** Lines 62-68 (the function body)

---

## Tests to Run

### Unit tests (automated)
- `uv run pytest tests/test_module2.py` — All tests must pass (live test skipped by default)
  - Test splitting into 12 rules with correct content
  - Test search ordering and scoring
  - Test filtering fake rule IDs

### Integration tests (manual CLI)
- `uv run build_index.py` — Must end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` — Must cite FIN-001; citations list only rules the reply names
- `uv run ask.py "What does rule FIN-099 say?" --as E012` — Must show no citation for FIN-099

### Code quality
- `uv run check.py` — All checks must pass

---

## What Will NOT Be Done

- No changes to the handbook download, cleaning, or embedding logic in `build_index.py`
- No changes to `open_collection()` or `embed_question()` helpers in `handbook_search.py`
- No changes to `handler.py`, `main.py`, `ui/`, or the locked test file
- No new dependencies or version changes (ChromaDB stays at 1.5.9)
- No new CLI commands or UI changes
- No additional features beyond the three required functions

---

## Order of Work

1. **Implement `split_into_rules()`** — This is independent and can be tested immediately
2. **Implement `search()`** — Depends on the index being built, but tests use fake index
3. **Implement `found_rule_ids()`** — Pure Python function, independent of the other two
4. **Run all tests** — Verify all three functions work together
5. **Build the real index** — Run `build_index.py` to create the ChromaDB index
6. **Test with CLI** — Verify end-to-end behavior with real questions

This order allows testing each function as soon as it's written, then verifying the full integration at the end.

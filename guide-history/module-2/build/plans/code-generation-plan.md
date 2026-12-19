# Code Generation Plan: Module 2

## Overview
Implement three functions in order: `split_into_rules()`, `search()`, and `found_rule_ids()`. After each function, tick its checkbox. After all three, run the full test suite and verification commands.

---

## Step 1: Implement `split_into_rules()` in `build_index.py`

- [ ] **1.1** Replace the `NotImplementedError` in `split_into_rules()` with implementation
- [ ] **1.2** Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [ ] **1.3** For each match, extract `rule_id` from group(1) and `title` from group(2)
- [ ] **1.4** Calculate text boundaries: start from match.end() (after the heading), end at the next match's start (or end of text)
- [ ] **1.5** Extract the text slice, strip leading/trailing whitespace
- [ ] **1.6** Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [ ] **1.7** Collect all rules into a list of dicts with keys: rule_id, title, text, full_content
- [ ] **1.8** Return the list

**Implementation approach:**
```python
def split_into_rules(text: str) -> list[dict]:
    rules = []
    matches = list(RULE_ID_PATTERN.finditer(text))
    
    for i, match in enumerate(matches):
        rule_id = match.group(1)
        title = match.group(2)
        
        # Text starts after the heading
        text_start = match.end()
        
        # Text ends at next heading or end of document
        text_end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        
        # Extract and trim the rule text
        rule_text = text[text_start:text_end].strip()
        
        # Build full content for embedding
        full_content = f"{rule_id} {title}\n\n{rule_text}"
        
        rules.append({
            "rule_id": rule_id,
            "title": title,
            "text": rule_text,
            "full_content": full_content
        })
    
    return rules
```

**Verification:**
- Parsing logic correctly identifies rule boundaries
- Whitespace trimming works (strip on the extracted text)
- Full content format matches the test expectation

---

## Step 2: Implement `search()` in `handbook_search.py`

- [ ] **2.1** Replace the `NotImplementedError` in `search()` with implementation
- [ ] **2.2** Call `embed_question(question)` to get the query vector
- [ ] **2.3** Call `open_collection()` to get the ChromaDB collection (don't catch exceptions)
- [ ] **2.4** Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [ ] **2.5** Extract the results from the query response (ids, distances, metadatas)
- [ ] **2.6** For each result, build a passage dict with metadata fields plus calculated score
- [ ] **2.7** Calculate score as `max(0.0, min(1.0, 1.0 - distance))` for each distance
- [ ] **2.8** Return list of passage dicts

**Implementation approach:**
```python
def search(question: str) -> List[dict]:
    # Get question embedding
    embedding = embed_question(question)
    
    # Open the ChromaDB collection (raises error if index missing)
    collection = open_collection()
    
    # Query for TOP_K most similar passages
    results = collection.query(
        query_embeddings=[embedding],
        n_results=TOP_K
    )
    
    # Build passage list with metadata and scores
    passages = []
    for i in range(len(results["ids"][0])):
        distance = results["distances"][0][i]
        metadata = results["metadatas"][0][i]
        
        # Calculate score: 1 - distance, clamped to [0, 1]
        score = max(0.0, min(1.0, 1.0 - distance))
        
        passages.append({
            "rule_id": metadata["rule_id"],
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        })
    
    return passages
```

**Verification:**
- ChromaDB query uses correct parameters (query_embeddings as a list, n_results)
- Results structure matches ChromaDB 1.5.9 API (nested lists)
- Score calculation clamps correctly
- All metadata fields are included in returned passages

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`

- [ ] **3.1** Replace the `NotImplementedError` in `found_rule_ids()` with implementation
- [ ] **3.2** Build a set of rule IDs from the passages for O(1) lookup
- [ ] **3.3** Use `RULE_ID.findall(reply)` to find all rule IDs in the reply
- [ ] **3.4** Filter the found IDs to keep only those in the passages set
- [ ] **3.5** Deduplicate while preserving order (using dict.fromkeys() or similar)
- [ ] **3.6** Return the filtered, deduplicated list

**Implementation approach:**
```python
def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    # Build set of rule IDs that the search found
    passage_ids = {p["rule_id"] for p in passages}
    
    # Find all rule IDs mentioned in the reply
    mentioned_ids = RULE_ID.findall(reply)
    
    # Keep only IDs that exist in passages, deduplicate preserving order
    filtered_ids = []
    seen = set()
    for rule_id in mentioned_ids:
        if rule_id in passage_ids and rule_id not in seen:
            filtered_ids.append(rule_id)
            seen.add(rule_id)
    
    return filtered_ids
```

**Verification:**
- Set lookup is efficient
- Order preservation works (first occurrence wins)
- Deduplication works (each ID appears once)
- Only IDs from passages are returned

---

## Step 4: Run Unit Tests

- [ ] **4.1** Run `uv run pytest tests/test_module2.py -v`
- [ ] **4.2** Verify all non-live tests pass (7 tests)
- [ ] **4.3** If any test fails, debug and fix before proceeding

**Expected output:**
```
test_the_handbook_splits_into_its_12_rules PASSED
test_each_rule_has_its_id_title_and_text PASSED
test_the_closest_rule_comes_first PASSED
test_passages_are_best_first_with_all_their_fields PASSED
test_only_rule_ids_the_search_found_are_kept PASSED
test_a_made_up_rule_is_never_shown_as_a_source PASSED
test_live_the_meal_question_finds_fin_001 SKIPPED
```

---

## Step 5: Build the Index

- [ ] **5.1** Run `uv run build_index.py`
- [ ] **5.2** Verify it completes without errors
- [ ] **5.3** Check the final output line says "Rules indexed: 12"

**Expected final output:**
```
============================================================
✓ Index building complete!
  - Handbook: handbook/finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

---

## Step 6: Test with CLI

- [ ] **6.1** Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] **6.2** Verify FIN-001 appears in the reply or citations
- [ ] **6.3** Verify citations list only contains rules mentioned in the reply
- [ ] **6.4** Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] **6.5** Verify FIN-099 does NOT appear in citations (may appear in reply text)

**Expected behavior:**
- First question cites FIN-001 with confidence "verified" or "partial"
- Second question shows no citations for FIN-099 (confidence may be "unsure")

---

## Step 7: Run Code Quality Checks

- [ ] **7.1** Run `uv run check.py`
- [ ] **7.2** Verify all checks pass (import, type, format, style)
- [ ] **7.3** Fix any issues before marking done

**Expected output:**
All checks should show PASS.

---

## Step 8: Final Verification

- [ ] **8.1** Review all three functions for completeness
- [ ] **8.2** Confirm no changes to given code (download, embed, handler, etc.)
- [ ] **8.3** Confirm ChromaDB version unchanged at 1.5.9
- [ ] **8.4** Write test report with real output quotes

**Test report will include:**
- Output from pytest showing all tests passed
- Output from build_index.py showing "Rules indexed: 12"
- Output from both ask.py commands showing correct citation behavior
- Output from check.py showing all PASS

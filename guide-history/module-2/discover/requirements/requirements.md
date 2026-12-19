# Requirements: Module 2 — RAG over the handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions from the company handbook instead of Gemini's memory. The desk searches the handbook for rules close to the question, gives those passages to Gemini, and shows as sources only rules that the search actually found—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into rule passages
The handbook must be parsed into individual rules, one passage per rule. Each rule has a heading matching the pattern `### **[ID] [Title]**` (such as `### **FIN-001 Meals**`), where ID is capital letters, hyphen, three digits. Each passage includes:
- `rule_id`: the ID (e.g., "FIN-001")
- `title`: the title text (e.g., "Meals")
- `text`: the rule's content from after the heading to the next heading (or end of document), trimmed of leading/trailing whitespace
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

Rules with valid IDs but empty text are included with empty strings. Sections without valid rule IDs are skipped.

**Test:** The saved handbook splits into exactly 12 rules; FIN-001 (Meals) contains "2,500" and does not contain "FIN-003".

### FR2: Search by semantic similarity
Given a question, return the TOP_K (5) handbook passages most similar by meaning, ordered best match first. Each passage includes the rule's metadata (rule_id, title, text, source from ChromaDB) plus a `score` between 0 and 1, calculated as `max(0.0, min(1.0, 1.0 - distance))` where distance is the cosine distance ChromaDB returns.

If the index has not been built, `open_collection()` raises a clear error telling the user to run `uv run build_index.py`. The search function must not catch this error.

**Test:** A fake embedder points a question at FIN-003; FIN-003 comes first with score > 0.99; all passages have scores in descending order, each between 0 and 1.

### FR3: Filter out fake rule IDs
Given Gemini's reply and the search's passages, return only the rule IDs that appear both in the reply and in the passages, in the order they first appear in the reply. Each ID appears at most once. Use plain Python and the given `RULE_ID` regex pattern (`\b[A-Z]+-\d{3}\b`), matching exact uppercase only. No AI call.

**Test:** Reply mentions FIN-099, FIN-001 and FIN-001 again; passages contain FIN-001 and FIN-003; result is `["FIN-001"]`.

## Guardrails

**G1: No secrets exposed**  
Keys stay in `.env`. The functions never read, print, or return API keys.  
*Enforcement:* Pre-commit check scans staged files for key patterns; the commit is blocked if any match.

**G2: Given code unchanged**  
The download, embedding, and storing logic in `build_index.py`; the helpers `open_collection()` and `embed_question()` in `handbook_search.py`; `handler.py`, `main.py`, `ui/`, and the locked test file remain unchanged.  
*Enforcement:* Code review against the module prompt's "given" list; the locked test file will fail if its behavior changes.

**G3: Real sources only**  
A rule ID that Gemini invents (such as FIN-099) is never shown as a source. Only IDs from the search results are returned.  
*Enforcement:* `found_rule_ids()` filters the reply's IDs against the passages list; the test checks that FIN-099 is not in the citations when the search didn't find it.

**G4: Dependencies pinned**  
ChromaDB stays at version 1.5.9 as specified in the project.  
*Enforcement:* No changes to `pyproject.toml` or `uv.lock`; check output confirms the version.

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Split into 12 rules with correct content | `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass |
| FR2: Search returns best matches with scores | `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass |
| FR3: Filter fake IDs | `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` pass |
| G1: No secrets | Key check command finds nothing in staged files |
| G2: Given code unchanged | Manual review; locked tests pass |
| G3: Real sources only | `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 |
| G4: Dependencies pinned | `uv run build_index.py` and all tests complete without version errors |

All tests use the saved handbook, a fake embedder, and a throwaway ChromaDB collection, so no API key is needed except for the live test (which is skipped by default).

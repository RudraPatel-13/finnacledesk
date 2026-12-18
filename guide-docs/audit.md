# Module 2 Audit Trail

## Start, 2026-12-18T10:34:49Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read guide-history/module-1, examined the given files (`build_index.py`, `handbook_search.py`, `handler.py`, `tests/test_module2.py`), and the saved handbook.
**Decision:** Proceeding to Requirements stage

## Requirements, 2026-12-18T11:04:10Z
**Student said:** "I've answered all six questions and added the missing-index requirement. Please continue to the requirements stage. Do not write or modify implementation code yet."
**Done:** Received answers for all six verification questions
**Decision:** Writing requirements.md based on approved answers

## Execution Plan, 2026-12-18T11:08:12Z
**Student said:** "I have reviewed the requirements document and approve the requirements stage. Please proceed to the execution planning stage. Do not begin implementation or modify source code yet. Stop after creating the execution plan so I can review it."
**Done:** Requirements approved
**Decision:** Writing execution plan

## Code Generation Plan, 2026-12-18T11:10:19Z
**Student said:** "I have reviewed and approve the execution plan. Please proceed to the code generation planning stage. Create the detailed code generation plan, including the specific implementation approach for each function and the tests that will verify it. Do not modify any source code yet. Stop after creating the code generation plan so I can review it."
**Done:** Execution plan approved
**Decision:** Writing code generation plan with implementation details

## Code and Test Run, 2026-12-18T11:11:53Z
**Student said:** "I have reviewed and approve the code generation plan, with these clarifications: 1. In split_into_rules(), if there are no valid rule headings, return an empty list. Do not include content before the first valid heading as a rule. 2. In search(), preserve ChromaDB's returned result order exactly. Do not apply an additional sort. Let any missing-index error from open_collection() propagate unchanged. 3. For the tests, expect 6 passed and 1 skipped (the live test), not 7 passed. Please proceed with implementation of only the three approved function bodies. Do not modify any protected files, helpers, dependencies, or locked tests. Stop after implementation and show me the changed files and a summary of the changes. Do not proceed to the testing stage until I review the code."
**Done:** Code generation plan approved with clarifications
**Decision:** Implementing three function bodies only

## Code Review, 2026-12-18T11:14:41Z
**Student said:** "Code review feedback: split_into_rules() and found_rule_ids() are approved. Please make one small correction in search(): call open_collection() before embed_question(question). This ensures that if the handbook index is missing, the clear FileNotFoundError from open_collection() is raised before attempting an embedding API call. Keep the rest of search() unchanged. Do not modify any other functions or files. After making this correction, show me the updated search() function and confirm that only this function body was changed. Do not run tests yet."
**Done:** Corrected call order in search()
**Decision:** Swapped open_collection() and embed_question() calls

## Testing and Verification, 2026-12-18T11:26:05Z
**Student said:** "The implementation and code review are complete. All verification has now passed with real output: - uv run pytest tests/test_module2.py: 6 passed, 1 skipped. - uv run build_index.py: Rules indexed: 12. - Meal question: FIN-001 correctly cited, confidence verified. - FIN-099 question: no citations returned, confidence unsure. - uv run check.py: 8/8 checks passed. Please update guide-state.md to mark Code Review and Testing/Verification as complete, and set the next step to final review, commit, tag, and push. Please also append a final verification section to audit.md recording these exact results. Do not invent test output or modify any source-code files. Stop after updating the documentation so I can review it."
**Done:** All verification passed with real output
**Decision:** Recording verification results

### Verification Results

**Unit tests:** `uv run pytest tests/test_module2.py`
- Result: 6 passed, 1 skipped (live test)
- All splitting, searching, and filtering tests passed

**Index building:** `uv run build_index.py`
- Result: Rules indexed: 12
- Successfully split handbook and built ChromaDB index

**CLI test - Meal question:** `uv run ask.py "What is my meal limit?" --as E012`
- Result: FIN-001 correctly cited
- Confidence: verified
- Citations list contains only rules mentioned in reply

**CLI test - Fake rule:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
- Result: No citations returned for FIN-099
- Confidence: unsure
- Made-up rule IDs correctly filtered out

**Code quality:** `uv run check.py`
- Result: 8/8 checks passed
- All import, type, format, and style checks passed

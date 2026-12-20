# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

## Your notes

**1.** In Module 3b, the request first goes through `guard.refusal_for()` in `handler.py`. If it is allowed, it is passed to `agent.answer()`, where the LangGraph workflow manages Gemini and MCP tools like `get_my_expense_claims`. This makes the system more organised instead of handling everything inside one function.

**2.** The system uses handbook search to find relevent information before generating an answer. It also checks whether the rule IDs mentioned by Gemini actually exist in the retrieved results. For example, a fake rule like FIN-099 gets removed, which helps reduce hallucinated policy references.

In Module 6, I added two eval scenarios in `evals/scenarios.yaml`. The normal receipt was automatically approved using AUTO-001, whereas the receipt with hidden instructions was sent for `manager_review`. All 14 eval cases passed, and none of the 5 answer cases contained unsupported rule IDs, giving a 0% hallucination rate.

**3.** The `get_my_expense_claims` tool only provides claims belonging to the employee making the request. It doesn't accept an employee ID as an argument. Instead, it gets the ID from `ctx.request_context.meta.asker_id`, provided by the MCP runtime. This prevents the AI from accessing another employee's private information.

The guard also checks requests before they reach Gemini. For example, if E017 asks about another employee using lowercase `e012`, the request is refused before making any AI or tool call. The test verifies that the AI call count remains zero. Additionally, the agent has a maximum limit of 4 AI calls to prevent unecessary loops.

In Module 4, I used the `decide_claim()` function in `claim_rules.py` to make expense decisions using Python rather than AI. It checks FIN-001, FIN-003 and FIN-008 and decides whether a claim should be approved, refused or sent for manager review. This makes the decision process more reliable because receipt instructions cannot directly manipulate the rules.

In Module 5, I implemented secure manager approval links using `links.py`. The `check_token()` function verifies the HMAC-SHA256 signature, checks the token format and expiry, and rejects tampered or expired links. The database also uses a conditional UPDATE so that the first manager decision is recorded and later clicks cannot overwrite it.

**4.** In Module 1, I added retry handling in `gemini_client.py` using exponential backoff. If the Gemini API fails, the system retries up to 3 times, waiting approximately 1 and 2 seconds between attempts. If all retries fail, it returns a controlled error message instead of allowing the server to crash.

**5.** The project uses fictional employee and company information, so actual employee or financial data is not sent to Gemini. I kept the API keys inside the `.env` file and made sure they were not exposed in Kiro conversations or GitHub commits. The employee identity is obtained through `ctx.request_context.meta.asker_id`, rather than trusting an ID entered in the chat or supplied by the AI.

**6.** One important algorithm I used in Module 2 is vector similarity search. The handbook is converted into embeddings, and the system compares them to find the most relevent passages using top-k retrieval. I also used a set to check whether rule IDs returned by the search are valid. In my testing, handbook search took as little as 0.58 seconds.

In Module 4, I used a Python set containing `(normalized_vendor, expense_date)` pairs to identify duplicate claims. Instead of comparing every claim repeatedly, I build the set from previous claims and use an `in` lookup. Vendor names are normalised by converting them to lowercase, removing punctuation and extra spaces, so names like "Cafe-Aroma" and "CAFE AROMA" are treated as the same vendor.

In Module 5, I used HMAC-SHA256 to create signed approval tokens. This helps detect if someone modifies the claim ID, decision or expiry in a link. I also implemented the first-click-wins logic using a conditional SQL UPDATE in `record_decision()`. By checking `cursor.rowcount`, the system knows whether the manager's decision was recorded succesfully or whether someone had already decided.

**7.** In my first successful Gemini test, the model generated 88 output tokens in around 4.85 seconds. Another response generated 50 tokens. I still need to verify the actual monetary cost in LangSmith because trace submission failed due to a connection issue.

The evaluation report showed 16 AI calls, with 16,752 input tokens and 1,598 output tokens. The estimated total cost was $0.0090 using the listed paid API rates, while the free-tier cost was ₹0. The median response latency was 3.73 seconds across the 12 eval cases that called Gemini. These numbers helped me understand the system's performance and efficency.

**8.** I developed a Finance Help Desk over seven modules using Python, Gemini, RAG, MCP, LangGraph and SQLite. My contributions included around 15 functions covering AI integration, document retrieval, security, expense decisions, manager approvals and automated testing. I followed Kiro's G.U.I.D.E. process, starting with requirements and planning before implementation and testing. Overall, 62 tests passed and 14 evaluation cases were configured for CI. I also maintained proper documentation, an audit trail and checked for exposed API keys before every commit.
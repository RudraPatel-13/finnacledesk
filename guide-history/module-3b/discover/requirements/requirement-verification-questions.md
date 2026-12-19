# Requirements Verification Questions

## Question 1: Staff ID pattern matching
When checking if the message names another employee's ID, should the guard:
- **A. Only match exact patterns like "E012" or "e012" (letter E followed by exactly 3 digits)** ✓ Recommended
- B. Also catch variations like "employee 012" or "staff 012"
- C. Also catch spelled-out numbers like "E zero one two"
- D. Other (please describe)

**Why A:** The task specifies "E012 or e012" as examples, suggesting the standard format. Catching more complex variations adds complexity without clear benefit for this module's scope.

[Answer]: A

---

## Question 2: Guard refusal message tone
The refusal message shown to employees should be:
- **A. Brief and direct: "You can only view your own claims. Contact Finance for help with other requests."** ✓ Recommended
- B. More detailed, explaining the security policy
- C. Very brief: "Access denied."
- D. Other (please describe)

**Why A:** Balances clarity with professionalism. Tells the employee what they can do (view their own) and where to go for help, without being either too terse or overly detailed.

[Answer]: A

---

## Question 3: Agent loop control
When the agent reaches 4 AI calls without an answer, should it:
- **A. Return empty reply (""), with steps showing what it tried** ✓ Recommended
- B. Return a fallback message like "I couldn't answer that. Please contact Finance."
- C. Raise an error
- D. Other (please describe)

**Why A:** The task says `handler.py` already turns an empty reply into FINANCE_TEAM_REPLY, so the agent just needs to return "" when it hits the limit. This keeps the agent simple.

[Answer]: A

---

## Question 4: Tool error handling in agent
When a tool call fails (raises an error), the agent should:
- **A. Pass the error to the model in the tool reply, let the model decide how to respond** ✓ Recommended
- B. Stop immediately and return the error to the user
- C. Retry the tool call
- D. Other (please describe)

**Why A:** The model might be able to answer from other tools, or explain the problem. `model_tools.tool_step()` already handles errors in the step display.

[Answer]: A

---

## Question 5: LangGraph state structure
The state dict passed between nodes should track:
- **A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), plus token counters** ✓ Recommended
- B. Only conversation and ai_calls, derive everything else at the end
- C. Add a "stop_reason" field to distinguish between normal end and limit reached
- D. Other (please describe)

**Why A:** Each node needs to append its step and update counters. Building steps as we go keeps the order right and makes the code clearer.

[Answer]: A

---

## Question 6: Testing approach for the guard
To verify the guard works, the test should:
- **A. Only test the guard function directly, as the locked test file already does** ✓ Recommended
- B. Also add an integration test through handler.handle()
- C. Test with more edge cases like "E12" (too short) or "E0123" (too long)
- D. Other (please describe)

**Why A:** The locked test file already covers the guard's contract (refuses other IDs, allows own ID or no ID) and tests integration through handler.handle(). No extra tests are needed to meet the success criteria.

[Answer]: A

---

## Assumptions
1. The staff ID pattern is exactly one letter 'E' (case-insensitive) followed by exactly 3 digits (e.g., E012, e017).
2. The agent should process tools in the order the model requests them (some models may request multiple tools in one call).
3. Each tool call counts as one step, even if the model requested multiple tools in one AI call.
4. The token counts from each AI call should be summed up and returned in the final result.
5. The LangGraph should start at the model node (not the tool node) since the first action is always asking the model what to do.
6. The agent's state changes are only made inside node functions, never in edge functions (as LangGraph ignores state changes in edges).

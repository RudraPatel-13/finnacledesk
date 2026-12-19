# Execution Plan: Module 3b

## Files to change

### 1. `guard.py`
**What changes:** Fill in `refusal_for(text, asker_id)` function.

**What it does:** Use `re.finditer()` with case-insensitive regex pattern `r'[Ee]\d{3}'` to find all staff IDs in the text. Check if any found ID is not the asker's ID (compare case-insensitively). If yes, return `{"title": "Access Restricted", "reason": "You can only view your own claims. Contact Finance for help with other requests."}`. Otherwise return None.

**Why this approach:** Regex with `finditer()` finds all occurrences, letting us check each one. Case-insensitive comparison handles both E012 and e012. The pattern `[Ee]\d{3}` matches the standard format shown in the data files.

### 2. `agent.py`
**What changes:** Fill in `answer(session, text, asker_id)` function.

**What it does:** Build a LangGraph StateGraph with:
- **State schema:** TypedDict with `conversation` (list), `ai_calls` (int), `steps` (list), `tool_results` (list), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `reply` (str), `session` (ClientSession), `asker_id` (str).
- **model_step node:** Increment `ai_calls`, call `model_tools.call_model()` with conversation and tools, append the AI's Content to conversation, append `ai_step()` to steps, update token counts, extract reply text if present.
- **tool_step node:** For each tool call in the last AI message, call `model_tools.call_tool()`, append result to `tool_results`, append `tool_step()` to steps. Create tool_reply message and append to conversation.
- **route_after_model edge:** If `ai_calls >= MAX_AI_CALLS`, return END. If the last AI message has tool_calls, return "tool_step". Otherwise return END.
- **Graph flow:** START → model_step → (route_after_model) → tool_step → model_step → ...

Initialize state with the user's message, session, and asker_id. Compile and invoke the graph. Return the final state's reply, steps, counts, and tool_results.

**Why this approach:** LangGraph's StateGraph manages the loop naturally. Nodes update state; edges route. The pattern matches the requirements: model decides, tools execute, model answers. The routing edge enforces the 4-call limit.

## Tests to run

1. `uv run pytest tests/test_module3b.py` - All locked tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - Should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - Should refuse with no AI/tool calls
5. `uv run check.py` - All checks must pass

## What we will not do

- Add conversation memory (each message is independent)
- Ask follow-up questions to the user (agent returns one reply)
- Create a YAML allow-list for tools (all MCP tools are available)
- Add logging beyond what's already traced to LangSmith
- Change any given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`, or the locked test file)

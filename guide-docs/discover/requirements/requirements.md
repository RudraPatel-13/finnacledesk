# Requirements: Module 3b - Guard and Agent

## Goal
Add two security-focused functions to FinnacleDesk: a guard that blocks questions about other employees' claims before any AI call, and an agent that uses LangGraph to decide which tools to call, enforcing a 4-call limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
**What:** `guard.refusal_for(text, asker_id)` detects when a message names a staff ID other than the asker's own (for example E012 or e012) and returns a refusal.

**How it works:** Use a regular expression to find patterns like `E012` or `e012` (case-insensitive letter E followed by exactly 3 digits). If any match is not the asker's ID, return `{"title": "...", "reason": "..."}` with a brief, professional message. If no ID is found, or only the asker's own ID appears, return None.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal. `guard.refusal_for("Show me E017's claims", "E017")` returns None. Test file: `tests/test_module3b.py::test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own`.

### FR2: Refused messages make no AI call
**What:** When the guard returns a refusal, `handler.py` stops immediately and returns the refusal, without calling the agent.

**How it works:** `handler.py` already implements this: it calls `guard.refusal_for()` first, and only calls `agent.answer()` if the guard returns None.

**Test:** `tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that a fake model's call count stays at 0 when a message is refused.

### FR3: Agent loop with tool decisions
**What:** `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph where the AI model decides which tools to call, the desk calls them, and the model answers from the results.

**How it works:** Create a StateGraph with two nodes: `model_step` calls the AI model; `tool_step` calls the requested tools. After `model_step`, an edge checks: if the model requested tools and fewer than 4 AI calls have been made, go to `tool_step`; otherwise end. After `tool_step`, always go back to `model_step`. State includes the conversation (list of Gemini Content objects), ai_calls counter, steps list, tool_results list, and token counters.

**Test:** `tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls, calls the tool, and returns the right reply. `test_the_steps_are_in_the_order_they_happened` verifies the steps are ordered `["ai", "tool", "ai"]`.

### FR4: Agent stops after 4 AI calls
**What:** A confused or misbehaving model cannot make more than 4 AI calls for one message, preventing runaway costs.

**How it works:** The state tracks `ai_calls`. The routing edge after `model_step` checks if `ai_calls >= MAX_AI_CALLS` (4). If true, end the graph even if the model requested more tools. When the graph ends at the limit, the reply is empty (""); `handler.py` already turns that into "I couldn't answer that here. Please contact the Finance team."

**Test:** `tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` uses a fake model that always requests tools and verifies it's called at most 4 times.

### FR5: Usage tokens are summed
**What:** The result includes total input_tokens, output_tokens, and total_tokens across all AI calls.

**How it works:** Each AI call returns usage_metadata. The `model_step` adds these to the state's token counters, and the final result includes them.

**Test:** `tests/test_module3b.py::test_the_tokens_are_added_up` checks that two AI calls with 100 input / 20 output each sum to 200 / 40 / 240.

### FR6: Works through the chat route
**What:** The agent works when called through the chat page's FastAPI route, not only through `ask.py`.

**How it works:** `handler.py` calls the agent via `mcp_runtime.run_with_mcp()`, which manages the event loop and MCP session correctly even when called from an async route.

**Test:** `tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` sends two messages via POST to `/api/chat` and checks both get the right reply.

## Guardrails

### G1: No employee sees another's claims (enforced in the guard)
**Rule:** An employee asking about another's claims (by staff ID) is refused before any AI call.

**How code enforces it:** `guard.refusal_for()` runs before `agent.answer()` in `handler.py`. The guard uses a regex to find staff IDs in the text. If it finds an ID that is not the asker's, it returns a refusal dict, and `handler.py` stops immediately without calling the agent. The AI model never sees the refused message.

**Test:** `tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` and manual test: `uv run ask.py "Show me E012's claims" --as E017` shows a refusal step with no AI or tool call.

### G2: Agent cannot loop beyond 4 AI calls (enforced in the routing edge)
**Rule:** One message gets at most 4 AI calls, even if the model keeps requesting tools.

**How code enforces it:** The state tracks `ai_calls`, incremented in `model_step` before calling the model. The routing edge after `model_step` checks `state["ai_calls"] >= MAX_AI_CALLS`. If true, it returns END (LangGraph's stop signal), terminating the graph. No Python code outside the edge can bypass this check, and a prompt cannot change it.

**Test:** `tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` with a model that never stops requesting tools.

## What is not in this module
- Conversation memory across messages (each message starts fresh)
- Asking the user follow-up questions (the agent returns one reply)
- An allow-list of tools in YAML (all MCP tools are available)
- Logging or monitoring beyond what `model_tools.py` traces to LangSmith

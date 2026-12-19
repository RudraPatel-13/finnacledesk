# Code Generation Plan: Module 3b

## guard.py

- [x] Import `re` module for regex pattern matching
- [x] Implement `refusal_for(text, asker_id)`:
  - [x] Define regex pattern `r'[Ee]\d{3}'` to match staff IDs (E012, e012, etc.)
  - [x] Use `re.finditer()` to find all matches in the text
  - [x] For each match, extract the ID and compare case-insensitively with asker_id
  - [x] If any non-matching ID found, return dict with title "Access Restricted" and helpful reason
  - [x] If no IDs found or only asker's ID, return None

## agent.py

- [x] Import required modules: `time`, `typing.TypedDict`, `langgraph.graph.StateGraph`, `langgraph.graph.END`
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `ClientSession` from `mcp` and `types` from `google.genai`
- [x] Define `State` TypedDict with fields:
  - [x] `conversation`: list of types.Content
  - [x] `ai_calls`: int
  - [x] `steps`: list of dicts
  - [x] `tool_results`: list of dicts
  - [x] `input_tokens`, `output_tokens`, `total_tokens`: int
  - [x] `reply`: str
  - [x] `session`: ClientSession
  - [x] `asker_id`: str
- [x] Implement `model_step(state: State) -> State`:
  - [x] Increment `ai_calls` by 1
  - [x] Call `call_model(state["conversation"], tools)` where tools come from `list_tools(state["session"])`
  - [x] Append the returned content to `state["conversation"]`
  - [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
  - [x] Add usage_metadata tokens to state's token counters
  - [x] If result has text, store it in `state["reply"]`
  - [x] Return updated state
- [x] Implement `tool_step(state: State) -> State`:
  - [x] Get the last message's tool_calls from conversation
  - [x] For each tool call:
    - [x] Record start time
    - [x] Try calling `call_tool(state["session"], call.name, call.args, state["asker_id"])`
    - [x] Catch exceptions and store as result
    - [x] Calculate elapsed time
    - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
    - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Create tool_reply message from all calls and results
  - [x] Append tool_reply to `state["conversation"]`
  - [x] Return updated state
- [x] Implement `route_after_model(state: State) -> str`:
  - [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return END
  - [x] Get last message from conversation
  - [x] If it has tool_calls, return "tool_step"
  - [x] Otherwise return END
- [x] Implement `answer(session, text, asker_id)`:
  - [x] Get tools list with `await list_tools(session)`
  - [x] Build StateGraph and add nodes: "model_step" and "tool_step"
  - [x] Set entry point to "model_step"
  - [x] Add conditional edge from "model_step" using `route_after_model`
  - [x] Add edge from "tool_step" back to "model_step"
  - [x] Compile the graph
  - [x] Initialize state with user message, session, asker_id, and zero counters
  - [x] Invoke the graph with initial state
  - [x] Extract and return dict with reply, steps, ai_calls, tokens, and tool_results

## Verification

- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] Run `uv run check.py` and verify all checks pass

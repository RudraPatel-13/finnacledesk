# Requirements: Module 3a — The Claims Tool

## Goal

Add a tool to the MCP server that lets employees retrieve their own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another employee's data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims where `employee_id` matches the asker's ID, sorted by `expense_date` in descending order (newest first).

**Test:** Call the tool as E017; verify the result contains only claim EXP-0033 (E017's one claim).

### FR2: Accept no inputs from the model
The tool takes zero arguments, enforced by a Pydantic model with no fields. The model cannot specify an employee ID in the tool call.

**Test:** Read the tool's input schema from the MCP server; verify it has no properties.

### FR3: Read who is asking from the request metadata
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. This value is set by `mcp_runtime.py`, not by the AI model.

**Test:** Trace a tool call in the logs and verify the asker_id is logged correctly.

### FR4: Return structured claim data
Each claim includes all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as a number), `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format, amounts are numeric (rupees).

**Test:** Call the tool as E017; verify claim EXP-0033 has `expense_date` "2026-12-07" and all eight fields.

### FR5: Handle unknown employees gracefully
If the asker_id doesn't match any employee in the data, return an empty list.

**Test:** Call the tool as E999; verify it returns an empty list.

## Guardrails

### G1: No asker means no data
If `asker_id` is missing from the request metadata, the tool raises an error. The desk must never call a tool without identifying who is asking.

**How enforced:** Check if `asker_id` is None; if so, raise `ValueError("Cannot retrieve claims without knowing who is asking")`.

**Test:** Call the tool with no `_meta`; verify it returns an error with "asker" in the message.

### G2: The model cannot choose the employee
The tool's input schema has zero fields. Even if the model tried to pass an employee_id argument, Pydantic validation would reject it.

**How enforced:** Use an empty Pydantic model (`class GetMyExpenseClaimsInput(BaseModel): pass`) for input validation.

**Test:** Inspect the tool schema; confirm `properties` is empty.

### G3: No secrets leak to standard output
The MCP server communicates over stdio. Any print() to stdout breaks the connection. All logging goes to stderr only.

**How enforced:** Use `logger.info()` which writes to stderr, never `print()`.

**Test:** Run the tool and verify the MCP connection stays open (the test suite would fail if stdout were corrupted).

## Out of Scope

- Filtering claims by status, date range, or category (the tool returns all of the asker's claims)
- Calculating totals or aggregates
- Validating or modifying claim data
- Caching the CSV in memory (the tool reads the file on every call)

# Module 3b: Execution Plan

## Files to change

### 1. `guard.py`
Fill `refusal_for(text, asker_id)`. Use `re.findall(r'[Ee]\d{3}', text)` to extract all staff IDs. If any found ID differs from asker_id (case-insensitive comparison), return `{"title": "Access Denied", "reason": "You can only view your own expense claims and information."}`. Otherwise return None.

### 2. `agent.py`
Fill `answer(session, text, asker_id)`. Import TypedDict, Annotated from typing, StateGraph and END from langgraph.graph, and types from google.genai. Define an AgentState TypedDict with conversation (list), ai_calls (int), steps (list), tool_results (list), input_tokens (int), output_tokens (int), total_tokens (int). Write three functions: model_step, tool_step, and route_after_model. Build the graph, compile it, run it with initial state, and return the final dict.

## Tests to run

1. `uv run pytest tests/test_module3b.py` — all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` — mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` — refused, steps show no AI call and no tool call
5. `uv run check.py` — every line passes

## What I will not do

- Change any given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)
- Add conversation memory (not in this module's scope)
- Add a question-back feature (full build only)
- Add a YAML allow-list for staff IDs (full build only)
- Change the MCP server (Module 3a already added get_my_expense_claims)

## Unit of work

This is one unit: implement the guard and the agent together, then verify all five success criteria. The guard is small (one regex check), and the agent's three functions (model step, tool step, routing edge) work as one piece. Testing them separately before integration would need mock state objects, which is more work than testing the complete flow.

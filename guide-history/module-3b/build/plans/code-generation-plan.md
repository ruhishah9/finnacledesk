# Module 3b: Code Generation Plan

## guard.py

- [x] **Step 1:** Import `re` at the top of guard.py
- [x] **Step 2:** Implement `refusal_for(text, asker_id)`: use `re.findall(r'[Ee]\d{3}', text)` to find all staff IDs, compare each to asker_id (case-insensitive), return `{"title": "Access Denied", "reason": "You can only view your own expense claims and information."}` if any differ, else return None

## agent.py

- [x] **Step 3:** Import required modules: `import time`, `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`, `from google.genai import types`, `from mcp import ClientSession`, and import the helpers from model_tools
- [x] **Step 4:** Define `AgentState` TypedDict with: conversation (list), ai_calls (int), steps (list), tool_results (list), input_tokens (int), output_tokens (int), total_tokens (int)
- [x] **Step 5:** Implement `model_step(state: AgentState, session: ClientSession, tools: list) -> AgentState`: call `call_model()`, increment ai_calls, append Content to conversation, append ai_step to steps, add usage_metadata to token totals, return state
- [x] **Step 6:** Implement `tool_step(state: AgentState, session: ClientSession, asker_id: str) -> AgentState`: get the last Content from conversation, loop over its tool_calls, call `call_tool()` for each (catching exceptions), store results in tool_results, append tool_step to steps, append tool_reply Content to conversation, return state
- [x] **Step 7:** Implement `route_after_model(state: AgentState) -> str`: check if last Content has text (return END), check if ai_calls >= MAX_AI_CALLS (return END), else return "tool_step"
- [x] **Step 8:** Implement `answer(session, text, asker_id)`: get tools from `list_tools(session)`, create initial state with user's Content, build StateGraph with model_step and tool_step nodes, add edge from START to model_step, add conditional edge from model_step using route_after_model, add edge from tool_step back to model_step, compile the graph, invoke it with initial state passing session/tools/asker_id, extract final state, build and return result dict

## Verification

- [x] **Step 9:** Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] **Step 10:** Run the five success criteria commands and verify outputs

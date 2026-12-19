# Module 3b: Requirements

## Goal

Add two functions to FinnacleDesk: a guard that refuses questions about other employees before any AI call, and an agent that lets the AI model choose tools, calls them, and answers from the results, stopping after 4 AI calls to control cost.

## Functional Requirements

### FR1: Guard refuses other employees' IDs
`guard.refusal_for(text, asker_id)` detects staff IDs in the message text. A staff ID is the letter E (case-insensitive) followed by exactly 3 digits, such as E012 or e012. If the message contains any staff ID other than the asker's own, the function returns `{"title": "...", "reason": "..."}` with a plain-English explanation. If the message contains no staff ID, or only the asker's own ID, it returns None and the message continues to the agent.

**How tested:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 returns a refusal dict with title and reason. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" from E017 both return None.

### FR2: Agent runs a model-tool loop
`agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with three parts: a model step that calls Gemini, a tool step that calls the requested MCP tools, and a routing edge that sends the graph back to the model after a tool call or ends it after the model's text answer. The state is a TypedDict holding the conversation (a list of Google genai Content objects), the AI call count, the steps list, the tool results list, and token usage totals (input, output, total). The function starts the conversation with the employee's message as a Content object, compiles the graph, and runs it.

**How tested:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers "Your last claim, EXP-0033, is pending." It checks that the reply is correct, ai_calls is 2, and the tool ran for E017. `test_the_steps_are_in_the_order_they_happened` checks the steps list is ["ai", "tool", "ai"].

### FR3: Model step calls Gemini and updates state
The model step calls `model_tools.call_model(conversation, tools)` where tools come from `model_tools.list_tools(session)`. It increments ai_calls, appends the model's Content to the conversation, appends an AI step (from `model_tools.ai_step()`), and adds the usage_metadata to the running token totals. The step returns the updated state. It does not change the routing decision; that happens in the edge.

**How tested:** `test_the_agent_calls_the_tool_then_answers` confirms ai_calls is 2 after one tool call. `test_the_tokens_are_added_up` checks that two AI calls with 100 input and 20 output each sum to 200 input, 40 output, 240 total.

### FR4: Tool step calls all requested tools
The tool step receives the model's last Content, which may contain multiple tool calls (each has .name, .args, and .id). For each call, the step calls `model_tools.call_tool(session, name, args, asker_id)`, catching any exception. It stores each result or exception in tool_results as `{"name": name, "data": result_or_exception}`, and appends a tool step (from `model_tools.tool_step()`). Then it builds the tool reply message (from `model_tools.tool_reply()`) and appends it to the conversation. The step returns the updated state.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks that tool_results contains get_my_expense_claims data with claim_id EXP-0033. Tool errors are tested implicitly by the helper design (model_tools.tool_step and tool_reply both accept exceptions).

### FR5: Routing edge ends after answer or limit
The routing edge is a function that looks at the state's conversation. If the model's last message contains text (not only tool calls), the edge returns END. If ai_calls has reached MAX_AI_CALLS (4), the edge returns END. Otherwise, if the model asked for tools, the edge returns the tool step's name to continue the loop.

**How tested:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools. It checks that the real model.calls and result["ai_calls"] are both at most 4.

### FR6: Answer returns reply, steps, usage, and tool results
The agent's return value is a dict with:
- `reply`: the final text from the last model call, or "" if stopped at the limit without text;
- `steps`: the list built during the graph run, in the order they happened (each AI call, each tool call);
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed from the model calls;
- `tool_results`: the list of `{"name": ..., "data": ...}` dicts from all tool calls.

**How tested:** `test_the_agent_calls_the_tool_then_answers` checks reply, ai_calls, and tool_results content. `test_the_steps_are_in_the_order_they_happened` checks the steps order. `test_the_tokens_are_added_up` checks the token sums. `test_two_messages_in_a_row_through_the_chat_page` runs the full flow twice through main.py's /api/chat route.

## Guardrails

**G1: No other employee's data leaves the guard.** A message naming another employee's staff ID is refused in `guard.refusal_for()` before `agent.answer()` runs. The guard checks the text with a regex pattern (`[Ee]\d{3}`), finds all matches, and refuses if any match differs from the asker's ID. This happens in handler.py before the MCP connection opens, so the refused message never reaches the AI model, never calls a tool, and costs nothing.

**How enforced in code:** The regex `re.findall(r'[Ee]\d{3}', text)` extracts all staff IDs. The guard refuses if `any(id.upper() != asker_id.upper() for id in found_ids)`. The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms model.calls is 0 and steps is ["refusal"].

**G2: The agent stops after 4 AI calls.** The routing edge checks `if state["ai_calls"] >= MAX_AI_CALLS: return END`. Even if the model keeps asking for tools (a confused model, or one stuck in a loop), the agent stops and returns what it has. This prevents runaway cost.

**How enforced in code:** The edge's condition is `state["ai_calls"] >= agent.MAX_AI_CALLS` where `MAX_AI_CALLS = 4`. The test `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that asks for tools 100 times, and confirms the real call count and result["ai_calls"] are both at most 4.

# Module 3b: Requirement Verification Questions

## Question 1: Staff ID pattern matching
When detecting another employee's staff ID in `guard.refusal_for()`, which approach should I use?

A. **Match E followed by exactly 3 digits (E012, e012), case-insensitive** *(Recommended: matches the examples and test patterns)*  
B. Match E followed by any number of digits  
C. Match E followed by 2 to 4 digits  
D. Other (please describe)

**Why:** The task examples show E012 and e012, and the test file uses E012, E013, and E017, all with exactly 3 digits.

[Answer]:A

---

## Question 2: Partial ID matching behavior
If the message contains "E012" as part of a larger word (like "FILE012"), should it be refused?

A. **Yes, refuse any occurrence of the pattern** *(Recommended: simpler, safer for privacy)*  
B. No, only refuse if E012 appears as a separate word  
C. Other (please describe)

**Why:** Word boundaries add complexity. A simple pattern match is easier to verify and errs on the side of caution.

[Answer]:A

---

## Question 3: LangGraph state structure
What should the agent's state TypedDict contain?

A. **conversation (list of Content), ai_calls (int), steps (list), tool_results (list), usage totals** *(Recommended: matches what answer() must return)*  
B. Only conversation and ai_calls  
C. Everything plus a separate "reply" field updated in steps  
D. Other (please describe)

**Why:** The return dict needs reply, steps, ai_calls, tokens, and tool_results. Building these in state makes the final assembly simple.

[Answer]:A

---

## Question 4: When to end the graph
The graph should end when:

A. **Model gives text answer OR ai_calls reaches MAX_AI_CALLS (4)** *(Recommended: matches the guardrail and normal completion)*  
B. Model gives text answer only  
C. ai_calls reaches MAX_AI_CALLS only  
D. Other (please describe)

**Why:** The task says "ends after the answer or after 4 AI calls."

[Answer]:A

---

## Question 5: Tool step error handling
If `call_tool()` raises an exception, what should the tool step do?

A. **Store the exception in tool_results, create an error step, pass it to the model** *(Recommended: model can explain the failure)*  
B. Store the exception and end the graph immediately  
C. Raise the exception to fail the whole message  
D. Other (please describe)

**Why:** model_tools.py has `tool_step()` that handles errors, and `tool_reply()` accepts Exception objects, so the pattern is to let the model see the error.

[Answer]:A

---

## Question 6: Gemini conversation format
LangGraph state will hold the conversation as a list. What goes in it?

A. **Google genai Content objects, as model_tools.py returns them** *(Recommended: matches the given helpers)*  
B. Plain dicts with "role" and "text"  
C. Strings only  
D. Other (please describe)

**Why:** `call_model()` returns `result["content"]` which is a Content object, and the task says to keep "Gemini's own reply" unchanged.

[Answer]:A

---

## Assumptions

1. The refusal message in `guard.refusal_for()` will be plain English explaining that the employee cannot ask about another person's data.
2. The agent's reply is the final text from the last AI call, or "" if stopped at the limit without text.
3. Steps are appended in order: AI step immediately after `call_model()`, tool step immediately after each `call_tool()`.
4. LangGraph's routing edge is a function that returns the next node's name or END.
5. The agent does not need to validate that the asker_id exists (handler.py already checked that).
6. All token counts (input, output, total) are summed across AI calls; tool calls don't have token usage.

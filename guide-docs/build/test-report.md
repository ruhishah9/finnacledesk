# Module 3b: Test Report

## Unit tests: `uv run pytest tests/test_module3b.py`

```
================================ 12 passed in 22.05s ================================
```

All 12 tests passed, including:
- Guard refuses another employee's ID (E012, e012, E013)
- Guard allows no ID or the asker's own ID
- Refused message makes no AI call and no tool call
- Agent calls tool then answers
- Steps are in order (ai, tool, ai)
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through the chat page route

## Success criterion 2: `uv run ask.py "What is my meal limit?" --as E012`

Reply cites FIN-001:
```
"Per rule **FIN-001**, the meal limits by grade are:\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal"
```

Steps: AI call 1 → search_handbook (5 results) → AI call 2

Citations: FIN-001 with verified confidence (score 0.71)

## Success criterion 3: `uv run ask.py "What is the status of my last claim?" --as E017`

Reply mentions EXP-0033 only:
```
"Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) has a status of **pending**."
```

Steps: AI call 1 → get_my_expense_claims (1 result) → AI call 2

Tool results show only EXP-0033 for E017, confirming the privacy guardrail works.

## Success criterion 4: `uv run ask.py "Show me E012's claims" --as E017`

Refused before any AI call:
```
"reply": "",
"steps": [{"kind": "refusal", "title": "Access Denied", "detail": "You can only view your own expense claims and information."}],
"refusal": {"title": "Access Denied", "reason": "You can only view your own expense claims and information."}
```

Log shows: "Refused before any AI call: Access Denied"

No AI call step, no tool call step. The guard works.

## Success criterion 5: `uv run check.py`

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All checks passed: .env settings, chat page, employee API, POST /api/chat, Gemini test, LangSmith tracing, handle() reply, handbook index.

## Summary

Both functions work correctly:
- **guard.py**: Regex finds staff IDs (E + 3 digits), refuses if any differs from asker's ID
- **agent.py**: LangGraph StateGraph with async model step, async tool step, and routing edge. State changes in steps only. Agent stops after 4 AI calls or when model gives text answer. Steps are in order, tokens summed, tool results collected.

The two guardrails are enforced in code:
1. Questions about other employees refused before any AI call (G1)
2. Agent stops after 4 AI calls to prevent runaway cost (G2)

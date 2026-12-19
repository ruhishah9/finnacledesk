# Execution Plan: Module 4

## Files to change

### claim_rules.py (modify)
Replace the `raise NotImplementedError()` line in `decide_claim()` with the implementation of the three business rules. This is the only application code file I will change.

## Work to do

### 1. Build the duplicate detection set
Create a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims`. Normalize each vendor by converting to uppercase and collapsing/stripping spaces. This one-time setup makes each duplicate check a fast lookup instead of looping through all earlier claims.

### 2. Check FIN-001: meal limit by grade
Look up the grade in `rules["meal_limit"]`. If the grade is not found (empty string or missing key), mark the check as failed but continue. If found, compare `claim["amount"]` ≤ limit. Build the check dictionary with a human-readable "checked" field showing the amount, the limit, and the grade.

### 3. Check FIN-003: 30-day deadline
Parse `claim["expense_date"]` as a date object. Calculate age as `(today - expense_date).days`. The check passes if age ≤ `rules["max_age_days"]`. Build the check dictionary showing the expense date, today's date, and the age in days.

### 4. Check FIN-008: duplicate detection
Normalize `claim["vendor"]` the same way as in step 1. Check if `(normalized_vendor, claim["expense_date"])` exists in the set. If it does, the check fails. Build the check dictionary showing the normalized vendor and date.

### 5. Decide based on the three checks
Follow the precedence rules:
- If FIN-001 failed (over limit or unknown grade): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- If FIN-003 failed: return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- If FIN-008 failed: return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- If all three passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

The checks list is always in order: FIN-001, FIN-003, FIN-008.

## Tests to run

1. `uv run pytest tests/test_module4.py` — all 11 tests in the locked test file must pass
2. `uv run pytest` — every test from earlier modules must still pass
3. End-to-end: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — should show "Approved automatically (AUTO-001)"
4. `uv run check.py` — no linting or type issues

## What I will not do

- I will not change `claim_decision.py`, `tests/test_module4.py`, or any other file. The existing receipt reading, confirmation flow, and storage are already complete.
- I will not add validation or error handling beyond what the requirements specify. The function trusts its caller.
- I will not add logging, comments beyond what's necessary for clarity, or extra features.

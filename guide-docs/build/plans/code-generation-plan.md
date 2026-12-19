# Code Generation Plan: Module 4

## Steps

- [x] **Step 1:** Build the duplicate detection set  
  Create a set by looping through `earlier_claims`. For each claim, normalize the vendor (uppercase, collapse multiple spaces to one, strip leading/trailing) and add `(normalized_vendor, expense_date)` to the set. This happens once at the start of the function.

- [x] **Step 2:** Parse the expense date  
  Convert `claim["expense_date"]` from string to date object using `date.fromisoformat()`. This lets us do date arithmetic instead of string comparison.

- [x] **Step 3:** Check FIN-001 (meal limit)  
  Look up `claim["grade"]` in `rules["meal_limit"]`. If found, check if `claim["amount"] <= limit`. If not found (empty grade or missing key), the check fails. Create the check dictionary with rule_id "FIN-001", name "Meal limit for grade", a human-readable "checked" field, and the boolean result in "passed".

- [x] **Step 4:** Check FIN-003 (deadline)  
  Calculate `age_days = (today - expense_date).days`. The check passes if `age_days <= rules["max_age_days"]`. Create the check dictionary with rule_id "FIN-003", name "Submitted within deadline", the comparison details in "checked", and the result in "passed".

- [x] **Step 5:** Check FIN-008 (duplicate)  
  Normalize `claim["vendor"]` the same way as in step 1. Check if `(normalized_vendor, claim["expense_date"])` is in the set. If it is, the check fails. Create the check dictionary with rule_id "FIN-008", name "No duplicate claim", the vendor and date in "checked", and the result in "passed".

- [x] **Step 6:** Build the checks list  
  Combine the three check dictionaries into a list in order: FIN-001, FIN-003, FIN-008.

- [x] **Step 7:** Decide the outcome  
  Use if/elif logic to return the appropriate decision:
  - If FIN-001 didn't pass: `{"decision": "manager_review", "decided_by": "", "checks": checks}`
  - Elif FIN-003 didn't pass: `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
  - Elif FIN-008 didn't pass: `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
  - Else all passed: `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

- [x] **Step 8:** Remove the NotImplementedError line  
  Delete the `raise NotImplementedError()` line from the original function.

- [x] **Step 9:** Run the module 4 tests  
  Execute `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] **Step 10:** Run the full test suite  
  Execute `uv run pytest` to ensure no earlier tests broke.

- [x] **Step 11:** Test the end-to-end flow  
  Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and confirm the output shows "Approved automatically (AUTO-001)".

- [x] **Step 12:** Run the linter and type checker  
  Execute `uv run check.py` and verify every line passes.

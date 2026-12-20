# Requirement Verification Questions: Module 4

## Questions

### Q1: When a claim fails multiple rules, which decision wins?
The tests show a duplicate that's also past the deadline returns "FIN-008". Should the order always be:
1. Duplicate (FIN-008) → refused
2. Deadline (FIN-003) → refused  
3. Meal limit (FIN-001) → manager_review if fails, approved if all pass

**Options:**
- A. Yes, check in that order and return the first failure
- B. Check meal limit first, then deadline, then duplicate
- C. Check all three and return the most severe failure
- D. Other (please describe)

**Recommended:** A — the tests expect FIN-008 to win over FIN-003, and checking duplicates early makes sense because it's about data integrity.

[Answer]:A

---

### Q2: For duplicate detection, should the normalized vendor comparison handle punctuation or just spaces and capitals?
For example, should "Café Aroma" match "Cafe Aroma" (without the accent)?

**Options:**
- A. Only normalize spaces (collapse multiple spaces, strip leading/trailing) and capitals (uppercase everything)
- B. Also remove punctuation and accents
- C. Keep all punctuation and accents, only handle spaces and capitals
- D. Other (please describe)

**Recommended:** A — the docstring says "ignoring capitals and extra spaces" and the test shows `"CAFE AROMA"` matching `"Cafe  Aroma "` (with extra spaces). Accents and punctuation stay as typed.

[Answer]:A

---

### Q3: When comparing the expense date age, is "today" included in the count?
If today is Dec 9 and the expense is Nov 9, that's 30 days difference. Does that pass (≤30) or fail (need <30)?

**Options:**
- A. 30 days old passes, 31 fails (the difference in days must be ≤30)
- B. 29 days old passes, 30 fails (the difference must be <30)
- C. Count by subtracting dates: (today - expense_date).days ≤ max_age_days
- D. Other (please describe)

**Recommended:** C (which is the same as A) — the test shows Nov 9 passing on Dec 9, which is exactly 30 days. The docstring says "at most max_age_days old".

[Answer]:C

---

### Q4: If the grade field is an empty string or the grade isn't in the meal_limit dictionary, what should decide_claim return?
The test `test_no_known_limit_for_the_grade_goes_to_the_manager` shows grade="" going to manager_review.

**Options:**
- A. manager_review with decided_by="" and FIN-001 marked as not passed
- B. refused with decided_by="FIN-001"
- C. approved if the other rules pass, treating unknown grade as having no limit
- D. Other (please describe)

**Recommended:** A — anything not clearly fine goes to manager_review, never to approval. The check fails but doesn't refuse outright.

[Answer]:A

---

### Q5: What should the "checked" field contain for each rule?
The test `test_each_check_says_what_was_compared` asserts that `check["checked"]` is truthy (not empty) and that `check["passed"]` is a boolean.

**Options:**
- A. A human-readable description like "₹2600 against limit of ₹2500 for grade 3"
- B. A short phrase like "amount vs limit"
- C. A data dump like "{'amount': 2600, 'limit': 2500}"
- D. Other (please describe)

**Recommended:** A — the "checked" field should explain what was compared so a person reviewing the decision understands it. Keep it plain and complete.

[Answer]:A

---

### Q6: Should decide_claim validate its inputs (for example, check that amount is positive or expense_date is a valid date)?
The function's docstring says it's pure and everything it needs arrives as arguments.

**Options:**
- A. No validation; trust that claim_decision.py has already cleaned the inputs
- B. Validate and raise an exception if inputs are malformed
- C. Validate and return manager_review if inputs are suspicious
- D. Other (please describe)

**Recommended:** A — the function is called by code we control (`claim_decision.py`), not by user input. Keep it simple and trust the caller. If garbage arrives, let it fail noisily in a test rather than silently returning manager_review.

[Answer]:A

---

## Assumptions

I'm assuming:
- The `claim` dictionary always has the five keys the docstring lists (employee_id, grade, vendor, expense_date, amount), even if some values are empty strings or zero.
- `expense_date` in the claim and in `earlier_claims` is always a string in "YYYY-MM-DD" format, not already a date object.
- `earlier_claims` might be empty (a first-time claimant) or might have many entries; the set-based lookup handles both.
- The order of checks in the returned list should match the order in the docstring: FIN-001, FIN-003, FIN-008.
- Each check needs four fields: `rule_id`, `name`, `checked`, `passed`.

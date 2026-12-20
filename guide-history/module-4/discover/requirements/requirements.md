# Requirements: Module 4 — Claim Decision Logic

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three business rules, all in pure Python with no AI, database, or file access. The function takes the claim details, the rule card, the employee's earlier claims, and today's date as arguments, making it easy to test.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. If the grade is empty or not in the rule card's meal_limit table, the check fails (but doesn't refuse: it goes to manager_review). The check passes when amount ≤ limit.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check the 30-day deadline (FIN-003)
The claim's expense_date must be at most `max_age_days` old (30 calendar days from today). Calculate age as `(today - expense_date).days`. A claim exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Detect duplicates (FIN-008)
Refuse a claim if the employee has already filed one with the same vendor and expense_date. Normalize vendors by converting to uppercase and collapsing multiple spaces into one, then stripping leading and trailing spaces. Build a set of `(normalized_vendor, date)` pairs from `earlier_claims` once at the start, so each duplicate check is a single lookup. A duplicate is refused with decided_by "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Return the first failure, or approval if all pass
Check the rules in this order: FIN-001, FIN-003, FIN-008. If FIN-001 fails (over the limit or unknown grade), return manager_review with decided_by "". If FIN-003 or FIN-008 fails, return refused with the failing rule_id. If all three pass, return approved with decided_by "AUTO-001".

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Include detailed checks in the result
Return a list of three check dictionaries in the order FIN-001, FIN-003, FIN-008. Each check has `rule_id`, `name` (a short title), `checked` (a human-readable description of what was compared, like "₹2600 against limit of ₹2500 for grade 3"), and `passed` (boolean).

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: No automatic approval for uncertain cases.** If the grade has no known limit, or any other situation makes the decision unclear, return manager_review, never approved. Only a claim that clearly passes all three rules gets approved.

**G2: Pure function with no side effects.** `decide_claim()` does not read files, query the database, call an AI, or check the system clock. Everything it needs arrives as arguments, which is what makes it testable and safe: it can't be fooled by prompt injection or confused by state.

**G3: Dates are compared as date objects, never as strings.** Parse `expense_date` with `datetime.date.fromisoformat()` before calculating age. This prevents "2026-11-08" being treated as older than "2026-12-07" in a string sort.

**How the code enforces these:**
- G1: The function has three explicit paths (approved, refused, manager_review) and defaults to manager_review when FIN-001 fails.
- G2: The function signature lists all inputs; the function body has no `open()`, no `import gemini`, no `datetime.date.today()`.
- G3: Convert the expense_date string to a date object immediately: `expense_date = date.fromisoformat(claim["expense_date"])`.

## Testing

Each requirement is tested in `tests/test_module4.py` (locked, do not change):
- **FR1 (meal limit):** Four tests cover at-limit, over-limit, grade-dependent limits, and unknown grades.
- **FR2 (deadline):** Two tests cover the 30-day boundary (passes) and 31 days (refused).
- **FR3 (duplicates):** Three tests cover exact duplicates, same vendor on different days (not a duplicate), and precedence over deadline.
- **FR4 (decision logic):** Two tests cover all-pass approval and rule precedence.
- **FR5 (checks list):** One test asserts that each check has a non-empty "checked" field and a boolean "passed" field.

The module is complete when `uv run pytest tests/test_module4.py` passes, the full test suite passes, the receipt flow works end-to-end, and `uv run check.py` reports no issues.

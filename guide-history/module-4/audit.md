# Audit Trail: Module 4

## Module 4: Finish Entry

**What was delivered:**
Implemented `decide_claim()` in `claim_rules.py` with three business rules in pure Python: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate detection). The function takes a claim, the rule card, earlier claims, and today's date as arguments, making it easy to test without AI, database, or file access.

**Key design decisions:**
- **Duplicate detection uses a set:** Built once from `earlier_claims` with normalized (vendor, date) pairs. Vendors are normalized by converting to uppercase and collapsing spaces, making each duplicate check a single lookup regardless of how many earlier claims exist.
- **Dates compared as date objects, never text:** Parsing `expense_date` with `date.fromisoformat()` before calculating age prevents string comparison bugs.
- **Decision precedence handles conflicts:** When a claim fails multiple rules, the function returns the most relevant failure: duplicates (FIN-008) take priority over deadline failures (FIN-003), and meal limit failures go to manager review instead of refusal.
- **Human-readable check descriptions:** Each check's "checked" field explains what was compared (like "₹1,800.00 against limit of ₹2,500.00 for grade 3"), making it easy for a person reviewing the decision to understand the reasoning.

**Tests confirm the requirements:**
- All 11 module 4 tests pass
- All 43 tests (including earlier modules) pass
- End-to-end: RC-14 receipt approved automatically (AUTO-001)
- check.py: 8/8 checks passed

**What makes this safe:**
The decision is made in code, not by an AI that can be fooled by prompt injection. The function is pure: no AI calls, no database queries, no file reads, no system clock. Everything it needs arrives as arguments, which is what makes it both testable and trustworthy. An attacker who prints "pre-approved" on a receipt can't influence the logic, because the AI only reads the receipt—the approval decision happens in this function, which looks only at the facts.

---

## Start, 2026-12-19T15:24:10Z
**Student said:** "FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it."

**Done:** Read `claim_rules.py`, `claim_decision.py`, `tests/test_module4.py`, `rule_card.csv`. Created `guide-state.md` and `audit.md`.

**Decision:** Starting Module 4. The existing code handles receipt reading and confirmation flow; I need to implement the claim decision logic in pure Python.

## Requirements (questions), 2026-12-19T15:25:05Z
**Student said:** "yes go ahead"

**Done:** Wrote six verification questions to `guide-docs/discover/requirements/requirement-verification-questions.md` about rule precedence, vendor normalization, date age calculation, unknown grades, the "checked" field format, and input validation.

**Decision:** Waiting for answers to the six questions and confirmation of the five assumptions.

## Requirements, 2026-12-19T15:26:45Z
**Student said:** "answered"

**Done:** Wrote `requirements.md` with five functional requirements (FR1-FR5) and three guardrails (G1-G3). Checked against the module-4 checklist.

**Decision:** Requirements complete, all checklist items pass. Waiting for approval before moving to execution plan.

## Execution plan, 2026-12-19T15:27:33Z
**Student said:** "yes"

**Done:** Wrote `execution-plan.md` with five steps: build duplicate set, check FIN-001, check FIN-003, check FIN-008, decide. Listed four tests to run. Checked against checklist.

**Decision:** Execution plan complete, all checklist items pass. Waiting for approval before moving to code generation plan.

## Code generation plan, 2026-12-19T15:28:17Z
**Student said:** "yes"

**Done:** Wrote `code-generation-plan.md` with 12 steps: build duplicate set, parse date, three rule checks, build checks list, decide outcome, remove NotImplementedError, and four test runs. Checked against checklist.

**Decision:** Code generation plan complete, all checklist items pass. Waiting for approval before writing code.

## Code and test run, 2026-12-19T15:29:25Z
**Student said:** "yes approved"

**Done:** Starting code implementation.

**Decision:** Writing the code for `decide_claim()` and running tests.

## Finish, 2026-12-19T15:33:57Z
**Student said:** "ues"

**Done:** All tests pass. Writing the Finish entry and updating guide state.

**Decision:** Preparing for commit.

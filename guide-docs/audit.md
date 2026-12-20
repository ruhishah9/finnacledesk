# G.U.I.D.E. Audit Trail: Module 5

## Start, 2026-12-20T05:08:25Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing code (`links.py`, `approvals.py`, `approval_pages.py`, and tests), created guide state and audit trail.
**Decision:** Starting Module 5. Next: write requirement verification questions.

## Requirements, 2026-12-20T05:10:18Z
**Student said:** "go ahead"
**Done:** Wrote requirement verification questions with four questions and five assumptions.
**Decision:** Waiting for answers.

## Requirements, 2026-12-20T05:14:48Z
**Student said:** "answered"
**Done:** Reviewed answers (all matched recommendations A, A, A, B) and wrote requirements.md.
**Decision:** Waiting for approval of requirements.

## Requirements, 2026-12-20T05:18:13Z
**Student said:** "go on"
**Done:** Requirements approved.
**Decision:** Moving to execution plan.

## Execution Plan, 2026-12-20T05:18:13Z
**Student said:** (continuing)
**Done:** Wrote execution-plan.md.
**Decision:** Waiting for approval.

## Execution Plan, 2026-12-20T05:18:58Z
**Student said:** "approved"
**Done:** Execution plan approved.
**Decision:** Moving to code generation plan.

## Code Generation Plan, 2026-12-20T05:18:58Z
**Student said:** (continuing)
**Done:** Wrote code-generation-plan.md with 6 steps.
**Decision:** Waiting for approval.

## Code Generation Plan, 2026-12-20T05:22:59Z
**Student said:** "approved"
**Done:** Code generation plan approved.
**Decision:** Starting code implementation.

## Code and Test Run, 2026-12-20T05:22:59Z
**Student said:** (continuing)
**Done:** Implemented all four functions in links.py and ran all tests successfully.
**Decision:** Waiting for student to run done checks and approve.

## Code and Test Run, 2026-12-20T05:33:18Z
**Student said:** "done"
**Done:** Student ran done checks and approved.
**Decision:** Moving to Finish.

## Finish, 2026-12-20T05:33:18Z
**Student said:** (continuing)
**Done:** Module 5 complete. Implemented four functions in links.py: sign() computes HMAC-SHA256, make_token() builds signed tokens, check_token() validates form/signature/expiry using constant-time comparison, record_decision() uses a guarded UPDATE for atomic "first click wins". All tests pass, links work correctly, no keys leaked.
**Decision:** Ready for commit.

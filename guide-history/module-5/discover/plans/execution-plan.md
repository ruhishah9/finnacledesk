# Module 5: Execution Plan

## Files to Change

**1. `links.py`** (the only file that changes)

Fill in four functions:
- `sign(payload: str, key: bytes) -> str` — compute HMAC-SHA256 and return as 64 hex characters
- `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str` — build the four-part token
- `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]` — validate form, signature, and expiry
- `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool` — guarded UPDATE, return True if first

Add imports: `import hmac` and `import hashlib` at the top of the file.

## Implementation Order

1. `sign()` — the foundation; other functions depend on it
2. `make_token()` — uses `sign()` to build tokens
3. `check_token()` — uses `sign()` to verify tokens
4. `record_decision()` — independent of the signature functions

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module5.py` — the locked tests for this module
2. `uv run pytest` — all tests, including earlier modules
3. `uv run approvals.py list` — shows waiting claims with links (file RC-10 as E013 if none exist)
4. `uv run approvals.py decide "<approve link>"` — records decision, then refuses second attempt
5. `uv run check.py` — lint and style checks

## What We Will Not Do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or print statements (the key must never appear in logs)
- Add database commits in `record_decision()` (the caller manages transactions)
- Add extra validation beyond the requirements (e.g., don't validate status values)
- Create new test files (the locked tests are sufficient)

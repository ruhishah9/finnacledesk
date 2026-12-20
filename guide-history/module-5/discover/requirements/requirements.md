# Module 5: Requirements

## Goal

Implement signed approval links with "first click wins" logic. A manager can approve or reject a claim by clicking a link. The link cannot be forged, and only the first decision is recorded, even if two clicks arrive simultaneously.

## Functional Requirements

**FR1: Cryptographic signature**  
Each token includes an HMAC-SHA256 signature (64 lowercase hexadecimal characters) computed over `claim_id.decision.expiry` using a secret key. Changing any character in the signed part or the signature itself makes the token invalid.

**FR2: Token validation**  
`check_token()` validates form, signature, and expiry. A token must have exactly four dot-separated parts: `claim_id.decision.expiry.signature`. The claim_id matches `EXP-\d+`, the decision is "approve" or "reject", the expiry is 1–12 digits, and the signature is 64 hex characters. A malformed token or signature mismatch returns `("invalid", "", "")`. A token at or after its expiry time returns `("expired", claim_id, decision)`. A valid, unexpired token returns `("ok", claim_id, decision)`.

**FR3: Atomic decision recording**  
`record_decision()` uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count determines the return value: 1 (True) if this was the first click, 0 (False) if someone already decided or the claim doesn't exist. The function does not commit; the caller manages the transaction.

**FR4: Token construction**  
`make_token()` builds a token by joining `claim_id.decision.expiry`, computing its signature with `sign()`, and appending the signature as the fourth part.

## Guardrails

**G1: Timing-attack protection**  
Signatures are compared using `hmac.compare_digest()`, never `==`. This ensures the comparison takes constant time, so an attacker cannot learn how many signature bytes matched by measuring response time.

**G2: Race condition protection**  
The WHERE clause in `record_decision()` includes `status = 'manager_review'`, ensuring only one UPDATE succeeds. Two simultaneous clicks cannot both pass: the second finds zero rows because the first already changed the status. No separate read-then-write; the row count tells us whether we won the race.

**G3: Key secrecy**  
The secret key in `data/approval.key` is never printed, logged, or committed. It is loaded from disk by `approvals.py` only when needed.

## How Each Requirement Will Be Tested

- **FR1 & FR2:** `tests/test_module5.py` checks that `sign()` produces the expected HMAC-SHA256 hex output, that `make_token()` builds the correct format, and that `check_token()` refuses altered tokens, wrong keys, bad forms, and expired tokens while accepting valid ones.

- **FR3:** The test creates an in-memory database with one claim in `manager_review` status. It calls `record_decision()` twice with different statuses and verifies the first returns True and updates the row, while the second returns False and changes nothing.

- **FR4:** The test calls `make_token()` and verifies the result starts with the signed parts and has four dot-separated components.

- **G1:** Code review confirms `hmac.compare_digest()` is used in `check_token()`.

- **G2:** Code review confirms the UPDATE's WHERE clause and that no separate SELECT precedes it.

- **Integration:** `uv run approvals.py list` shows real links; `uv run approvals.py decide "<link>"` records the decision once and refuses a second attempt.

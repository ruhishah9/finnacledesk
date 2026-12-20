# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` after the existing `import sqlite3`
- [x] Add `import hashlib` after `import hmac`

## Step 2: Implement `sign()`
- [x] Convert `payload` string to UTF-8 bytes
- [x] Create HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest and convert to lowercase hexadecimal string using `.hexdigest()`
- [x] Return the 64-character hex string

## Step 3: Implement `make_token()`
- [x] Build the payload by joining `claim_id`, `decision`, and `str(expires_at)` with dots
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `payload + "." + signature` (the four-part token)

## Step 4: Implement `check_token()`
- [x] Split the token by dots; if not exactly 4 parts, return `("invalid", "", "")`
- [x] Unpack the four parts as `claim_id`, `decision`, `expiry_str`, `provided_sig`
- [x] Validate the form using the patterns from the docstring:
  - Claim ID: starts with "EXP-" followed by digits
  - Decision: exactly "approve" or "reject"
  - Expiry: 1-12 digits
  - Signature: exactly 64 lowercase hex characters
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert `expiry_str` to integer
- [x] Rebuild the payload (`claim_id.decision.expiry_str`) and compute its signature with `sign()`
- [x] Compare signatures using `hmac.compare_digest(computed_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement `record_decision()`
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if row count is 1 (first click), `False` otherwise
- [x] Do NOT call `conn.commit()` (the caller owns the transaction)

## Step 6: Verify implementation
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` to ensure earlier tests still pass
- [x] Run `uv run check.py` for linting

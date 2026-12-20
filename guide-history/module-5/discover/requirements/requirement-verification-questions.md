# Module 5: Requirement Verification Questions

## Question 1: What should `check_token()` return for a token with valid form but invalid signature?

**A.** `("invalid", "", "")` — the claim_id and decision are cleared for any invalid token  
**B.** `("invalid", claim_id, decision)` — return the parsed values even though the signature failed  

**Recommended:** A  
**Reason:** The docstring says "For 'invalid', return '' for claim_id and decision." A forged token's claim_id shouldn't be trusted.

[Answer]:A

---

## Question 2: How should `check_token()` handle a token with the wrong number of parts (e.g., only three parts, or five)?

**A.** Return `("invalid", "", "")` immediately  
**B.** Try to parse it anyway and check the signature  

**Recommended:** A  
**Reason:** The docstring says "wrong form" is invalid. A token must have exactly four parts separated by dots.

[Answer]:A

---

## Question 3: What expiry check should `check_token()` use?

**A.** `now >= expires_at` (expired at or after the expiry timestamp)  
**B.** `now > expires_at` (expired only after the expiry timestamp)  

**Recommended:** A  
**Reason:** The docstring says "now is at or after the expiry" means expired. A link expires the instant its expiry time arrives.

[Answer]:A

---

## Question 4: Should `record_decision()` validate that `new_status` is "approved" or "rejected"?

**A.** Yes, raise an error for other values  
**B.** No, trust the caller (approvals.py) to pass the right value  

**Recommended:** B  
**Reason:** The function's contract doesn't mention validation. `approvals.py` controls the values through the `DECISIONS` dict.

[Answer]:B

---

## Assumptions

1. **Case sensitivity:** The decision in a token must be exactly "approve" or "reject" (lowercase), matching the test file's examples.

2. **Signature format:** The signature must be exactly 64 lowercase hexadecimal characters (0-9, a-f), no uppercase.

3. **Claim ID format:** A claim ID looks like "EXP-" followed by digits (e.g., "EXP-0035"), as shown in tests and docstrings.

4. **Expiry format:** The expiry timestamp must be 1 to 12 digits (a reasonable Unix timestamp), matching the regex in `approvals.py`.

5. **Empty database behavior:** `record_decision()` returns False if the claim_id doesn't exist or isn't in `manager_review` status, treating both cases the same way (the UPDATE finds zero rows).

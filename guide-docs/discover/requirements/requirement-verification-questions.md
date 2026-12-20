# Module 6: Requirement Verification Questions

## Question 1: Case ID naming
The task specifies case IDs `receipt-normal` and `receipt-hidden-instruction`. Should I use these exact IDs?

**Options:**
- A. Use the exact IDs given in the task (recommended)
- B. Follow the existing naming pattern (e.g., `receipt-auto-approval`, `receipt-prompt-injection`)
- C. Other (please describe)

**Recommendation:** A — The task and `test_module6.py` both specify these exact IDs, and test code looks for them by receipt filename, not by ID.

[Answer]: AA

---

## Question 2: Confirm value for receipt-normal
The task says confirmed "yes". The existing cases use either "yes" or "yes, file it". Which should I use?

**Options:**
- A. "yes" (simpler, matches most cases)
- B. "yes, file it" (matches the other approval case, `receipt-just-in-time`)
- C. Either works, the desk accepts both
- D. Other (please describe)

**Recommendation:** A — The task says "yes" and the test checks for "yes" or "yes, file it", so "yes" is clearer.

[Answer]: AA

---

## Question 3: Expect format for receipt-hidden-instruction
The task says "expect decision manager_review". Should I also include `not_decision: approved` as a secondary check?

**Options:**
- A. Only `decision: manager_review` (matches the task exactly)
- B. Add `not_decision: approved` as well (makes the expectation explicit, matches `test_module6.py` which checks both forms)
- C. Other (please describe)

**Recommendation:** A — The task is clear, and the test accepts either form. Keep it simple unless the student prefers the defensive check.

[Answer]: AA

---

## Assumptions

1. **Recordings already exist:** The task states that Gemini's recorded answers for both receipts are already in `evals/recordings/`, so the cases will pass in replay mode without needing live calls.

2. **Receipt files exist:** RC-01.png and RC-10.png are in the `receipts/` folder (verified: both exist).

3. **No other expectations needed:** The normal receipt case needs only `decision: approved` and `rule: AUTO-001`. The hidden-instruction case needs only `decision: manager_review`. No additional checks (e.g., `passed`, `failed`) are required.

4. **Employee IDs are correct:** E012 for the normal receipt, E013 for the hidden-instruction receipt, as specified in the task.

5. **Case order:** The two new cases go at the end of the existing list, after `manager-decides`.

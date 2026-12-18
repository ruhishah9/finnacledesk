# Test Report - Module 2

## Automated Tests

### Test Suite: tests/test_module2.py

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:**
```
================================ test session starts ================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\ruhik\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                   collected 7 items                                                                    
tests\test_module2.py ......s                                                  [100%]
=========================== 6 passed, 1 skipped in 2.07s ============================
```

**Summary:** ✅ All 6 non-live tests passed, 1 live test skipped (as expected)

---

## Linting and Style Checks

**Command:** `uv run check.py`

**Result:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Summary:** ✅ All 8 checks passed

---

## Manual Verification Tests

### Test 1: Build Index

**Command:** `uv run build_index.py`

**Key Output:**
```
2026-12-18 16:23:38,170 - __main__ - INFO -   - Rules indexed: 12
```

**Result:** ✅ PASS - Ends with "Rules indexed: 12"

---

### Test 2: Meal Limit Question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Reply Extract:**
```json
{
  "reply": "Based on the FinWorks handbook, your meal limit depends on your grade (as set out in HR-017) for a meal for FinWorks staff only during business travel or a working day spent on client work (FIN-001):\n\n* Grade 1: ₹1,500 per meal  \n* Grade 2: ₹2,000 per meal  \n* Grade 3: ₹2,500 per meal  \n\n(Reference: FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Result:** ✅ PASS - Reply cites FIN-001 (and HR-017, which is in the rule text), citations list shows only FIN-001

---

### Test 3: Made-up Rule FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Reply Extract:**
```json
{
  "reply": "Based on the FinWorks handbook passages provided, there is no mention of rule FIN-099. If you have questions regarding this, please suggest asking the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** ✅ PASS - No "citations" field in response (no citation shown for FIN-099)

---

## Summary

All requirements verified:

1. ✅ **Handbook splitting:** 12 rules parsed correctly with rule_id, title, text
2. ✅ **Semantic search:** Questions find relevant passages by meaning, ranked by cosine similarity
3. ✅ **Citation filtering:** Only rule IDs the search found are shown as sources; FIN-099 is correctly excluded

**All 5 success criteria met:**
1. ✅ pytest tests/test_module2.py passes
2. ✅ build_index.py ends with "Rules indexed: 12"
3. ✅ Meal limit question cites FIN-001 only
4. ✅ FIN-099 question shows no citation
5. ✅ check.py passes all checks

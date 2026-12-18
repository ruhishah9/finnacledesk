# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook, a rule's text runs from after its heading to the next heading. If two rules appear consecutively like:

```
### **FIN-001 Meals**
Text about meals...

### **FIN-003 Submission deadline**
Text about deadlines...
```

Should FIN-001's text include any whitespace or newlines before FIN-003's heading?

**A.** Include trailing whitespace and blank lines (keep everything until the next `###`)  
**B.** Strip all leading and trailing whitespace from each rule's text  
**C.** Keep one trailing newline but strip other whitespace  
**D.** Other (please describe)

**Recommended:** B - The tests check that "FIN-003" does not appear in FIN-001's text, so clean trimming prevents any heading leakage.

[Answer]:B

---

## Question 2: Score calculation edge cases
The score is `1 - cosine_distance`, clamped between 0 and 1. What should happen if Chroma returns a negative distance (which shouldn't happen with cosine, but could be a rounding artifact)?

**A.** Clamp negative distances to 0.0 before calculating score (so score becomes 1.0)  
**B.** Return score as-is even if above 1.0  
**C.** Raise an error if distance is negative  
**D.** Other (please describe)

**Recommended:** A - The requirement says "kept between 0 and 1", which implies clamping for robustness.

[Answer]:A

---

## Question 3: Rule ID matching in found_rule_ids()
When scanning the reply for rule IDs, should the function be case-sensitive?

**A.** Case-sensitive: only match uppercase IDs like "FIN-001"  
**B.** Case-insensitive: match "fin-001" or "FIN-001"  
**C.** Normalize the reply to uppercase before matching  
**D.** Other (please describe)

**Recommended:** A - The pattern `RULE_ID` is `\b[A-Z]+-\d{3}\b`, which only matches uppercase. Gemini should return properly formatted IDs.

[Answer]:A

---

## Question 4: Multiple mentions of the same rule ID
If the reply mentions "FIN-001" three times, should `found_rule_ids()` return it once or three times?

**A.** Return each rule ID only once (deduplicate)  
**B.** Return every occurrence in order (possibly with duplicates)  
**C.** Return in order of first mention, deduplicated  
**D.** Other (please describe)

**Recommended:** C - The requirement says "in the order the reply first names them", which implies preserving order but showing each ID once.

[Answer]:C

---

## Question 5: Empty search results
If `search()` is called but the collection has no data or the query returns no results, what should happen?

**A.** Return an empty list `[]`  
**B.** Return a list with a warning dict  
**C.** Raise an exception  
**D.** Other (please describe)

**Recommended:** A - The handler already checks `if passages:`, so an empty list is the expected signal for "no results".

[Answer]:A

---

## Assumptions

Based on the existing code and tests, I'm assuming:

1. **The handbook has exactly 12 rules** in the saved copy, all matching the pattern `### **[A-Z]+-\d{3} Title**`
2. **Chroma's query() returns results with `distances` and `metadatas`** fields that we'll use to build the passages
3. **The `full_content` format** is `"{rule_id} {title}\n\n{text}"` as shown in the docstring
4. **TOP_K is 5** as defined in `handbook_search.py`, so we return at most 5 passages
5. **The given RULE_ID pattern in `build_index.py`** captures group 1 as rule_id and group 2 as title
6. **The collection's metadata** already has `rule_id`, `title`, `text`, and `source` fields from how `build_index.py` stores them

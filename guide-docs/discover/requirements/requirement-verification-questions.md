# Requirements Verification Questions - Module 3a

Please answer each question below. Mark your choice with an X, and fill in the [Answer] line.

---

## Question 1: How should the tool sort claims when there are multiple claims on the same date?

The test expects claims sorted "newest first" by submission date (`submitted_on`). If two claims have the same `submitted_on` date, should we:

A. Leave them in the order they appear in the CSV (stable sort)
B. Sort by claim_id as a tiebreaker (EXP-0033 before EXP-0027)
C. Sort by expense_date as a tiebreaker
D. Other (please describe)

**Recommended:** A - Stable sort is simplest and the test only checks the order of claim_ids, which currently have different submission dates.

**Why:** The CSV has only one claim per date in the test data, so this edge case won't appear in testing. A stable sort keeps the implementation simple.

[Answer]: A

---

## Question 2: Should the tool validate that the employee_id exists in employees.csv?

The test expects an unknown employee (E999) to get an empty list. Should we:

A. Return an empty list for any asker_id, whether they exist in employees.csv or not
B. Check employees.csv and raise an error if the asker_id is not found
C. Check employees.csv and log a warning but return an empty list
D. Other (please describe)

**Recommended:** A - Return an empty list without checking employees.csv.

**Why:** The test explicitly expects `claims_for("E999") == []`, so an unknown employee should get an empty list, not an error. This also means we don't need to read employees.csv at all.

[Answer]: A

---

## Question 3: What should happen if expense_claims.csv is missing or unreadable?

Should the tool:

A. Raise an error that stops the tool call
B. Log an error to stderr and return an empty list
C. Return an error message in the JSON response
D. Other (please describe)

**Recommended:** A - Raise an error that stops the tool call.

**Why:** If the data file is missing, the system is misconfigured. The tool should fail clearly rather than silently returning empty results, which would look like "you have no claims."

[Answer]: A

---

## Question 4: Should the tool include all columns from the CSV, or only specific fields?

The test checks for eight specific fields. Should we:

A. Return all columns that exist in expense_claims.csv
B. Return only the eight fields the test expects: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on
C. Return the eight fields plus decided_by (which exists in the CSV)
D. Other (please describe)

**Recommended:** A - Return all columns from the CSV.

**Why:** This keeps the tool simple and future-proof. If a ninth column is added to the CSV later, the tool automatically includes it. The test only checks that the required eight fields are present, not that extra fields are absent.

[Answer]: A

---

## Question 5: How should the tool handle malformed or incomplete rows in the CSV?

If a row is missing required fields (e.g., no claim_id or employee_id), should we:

A. Skip the row and log a warning to stderr
B. Raise an error that stops the tool
C. Include the row with null/empty values for missing fields
D. Other (please describe)

**Recommended:** A - Skip the row and log a warning to stderr.

**Why:** The CSV is synthetic test data and should be well-formed, but defensive coding says we should handle bad data gracefully. Skipping bad rows lets the tool return the valid claims while alerting us to data problems.

[Answer]: A

---

## Question 6: Should amounts be returned as strings, integers, or floats?

The CSV has amounts like 650, 900, 4200. The test checks that amounts exist but doesn't check their type. Should we:

A. Return them as integers (650, 900, 4200) since the CSV has no decimal points
B. Return them as floats (650.0, 900.0, 4200.0) since they represent rupees and might have paise
C. Return them as strings ("650", "900", "4200") exactly as they appear in the CSV
D. Other (please describe)

**Recommended:** A - Return as integers.

**Why:** The description says "amounts in rupees" and the CSV data is all whole numbers. Integers match the data format and are simpler than floats. If paise are needed later, the CSV format would change to include decimals.

[Answer]: A

---

## Assumptions

Based on the task, tests, and given files, I am making these assumptions:

1. **CSV encoding:** The CSV files use UTF-8 encoding (Python's default for text files).

2. **Date format in CSV:** The dates in the CSV are already in YYYY-MM-DD format, so no conversion is needed.

3. **Tool location:** The tool will be added at the end of `finnacle_mcp_server/server.py`, after the comment "# Module 3a: add the get_my_expense_claims tool below this line."

4. **Logging approach:** We'll use the existing `logger` instance from `server.py` to log to stderr, following the pattern of `search_handbook`.

5. **Error message wording:** When asker_id is missing, the error will say something like "No asker identified" or "asker_id is required" to match the test's expectation that "asker" appears in the error message.

6. **Path to CSV:** The tool will read `data/expense_claims.csv` using a path relative to the project folder, similar to how other data files are accessed.

Please review these assumptions and let me know if any need adjustment.

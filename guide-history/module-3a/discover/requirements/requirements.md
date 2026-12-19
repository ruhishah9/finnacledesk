# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims as JSON. The tool enforces data privacy: an employee sees only their own claims, never another person's.

## Functional Requirements

### FR1: Tool Declaration
The tool is declared with `@mcp.tool()` and named `get_my_expense_claims`. It accepts zero inputs (enforced by a Pydantic model with no fields), so the AI model has no way to specify an employee ID.

**Test:** `test_the_tool_takes_no_inputs()` checks that the tool's input schema has no properties.

### FR2: Identify the Asker
The tool reads the asker's employee ID from the request context using `getattr(ctx.request_context.meta, "asker_id", None)`. If no asker is present, the tool raises an error containing the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused()` calls the tool with no meta and expects `isError` to be true with "asker" in the error message.

### FR3: Filter by Employee
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker's ID. If the asker has no claims (or the asker ID doesn't exist in the data), the tool returns an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims()` checks that E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims()` checks that E999 gets an empty list.

### FR4: Sort Newest First
Claims are sorted by `submitted_on` date in descending order (newest first). If two claims have the same submission date, they remain in their CSV order (stable sort).

**Test:** `test_claims_come_newest_first()` checks that E012's two claims appear as EXP-0031, then EXP-0027 (submitted 2026-12-02 and 2026-11-21).

### FR5: Return All Fields
Each claim is returned as a JSON object with all columns from the CSV. The required fields are `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, and `submitted_on`. Dates are in YYYY-MM-DD format, and amounts are integers (rupees).

**Test:** `test_each_claim_has_the_described_fields()` checks that E017's claim includes all eight fields and that `expense_date` is "2026-12-07".

### FR6: Tool Description
The tool's docstring describes what it returns, the format of each field, and that it takes no input. This description is what the AI model sees when deciding whether to call the tool.

**Test:** Manual inspection of the docstring and `test_the_tool_exists()` confirming the tool is listed.

## Guardrails

**G1: No Cross-Employee Access**  
The tool never accepts an employee ID as input. It reads the asker from the system (request context meta), which the AI model cannot change. This enforces that an employee can only retrieve their own claims.

**How enforced:** The Pydantic input model has zero fields. The tool calls `asker_id_from(ctx)` and uses only that value to filter the CSV.

**G2: Fail Clearly on Missing Data**  
If `data/expense_claims.csv` is missing or unreadable, the tool raises an error rather than returning an empty list. This prevents silent failures that look like "you have no claims."

**How enforced:** The file read operation is not wrapped in a try-except that returns an empty list. File I/O errors propagate as exceptions.

**G3: Log Only to stderr**  
The MCP server communicates over stdout, so any logging must go to stderr. The tool uses the existing `logger` instance, which is configured to write to stderr.

**How enforced:** Use `logger.info()` and `logger.warning()` for all messages. No `print()` calls.

**G4: Handle Malformed Data Gracefully**  
If a CSV row is missing required fields (e.g., no `employee_id`), the tool skips that row and logs a warning to stderr. This prevents one bad row from breaking the entire response.

**How enforced:** When parsing the CSV, check that each row has an `employee_id` before processing it. If missing, log and continue to the next row.

## Testing Approach

- **Unit tests:** `uv run pytest tests/test_module3a.py` covers all functional requirements.
- **CLI check:** `uv run tools_check.py --as E017` and `--as E012` verify the tool returns the correct claims for different employees.
- **Code quality:** `uv run check.py` confirms the code meets project standards (style, type hints, etc.).

Each test uses real MCP connections and reads the actual CSV files, so they verify the complete integration, not just isolated functions.
